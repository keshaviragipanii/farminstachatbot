from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.utilities import SQLDatabase
from langchain_core.prompts import PromptTemplate
from sqlalchemy import create_engine
import os
from datetime import datetime
from dotenv import load_dotenv
from db_connection import get_sqlalchemy_engine

import re

load_dotenv()

# Initialize Database with strict table whitelist - moved up to be safe
# But llm needs to be dynamic now


# Initialize Database with strict table whitelist
engine = get_sqlalchemy_engine()
# Explicitly allowing only the new schema tables
db = SQLDatabase(engine, include_tables=['users', 'advantaplancards', 'designations', 'input_companies', 'users_locations', 'roles'])

def _extract_content(content):
    if isinstance(content, str):
        return content
    elif isinstance(content, list):
        final_text = ""
        for part in content:
            if isinstance(part, dict) and "text" in part:
                final_text += part["text"]
            else:
                final_text += str(part)
        return final_text
    else:
        return str(content)

def get_rbac_response(question, allowed_ids, chat_history=[], model_name=None):
    """
    Generates a response to the user query, engaging with the database strictly within allowed_ids.
    """
    # Initialize LLM dynamically
    current_model = model_name if model_name else os.getenv("GEMINI_MODEL", "models/gemini-3-flash-preview")
    llm = ChatGoogleGenerativeAI(
        model=current_model,
        temperature=0,
        google_api_key=os.getenv("GOOGLE_API_KEY")
    )
    try:
        # 1. SQL Generation Step
        # Manually fetch table info to avoid chain magic issues
        table_info = db.get_table_info()
        
        # Format allowed_ids
        ids_string = ", ".join([f"'{str(id)}'" for id in allowed_ids])
        
        system_instruction = f"""You are a PostgreSQL expert. Given an input question, create a syntactically correct PostgreSQL query to run.
        
        **CRITICAL SECURITY RULE:**
        You are querying data for a specific user scope. You MUST restrict every single query you generate to only the User IDs provided below.
        
        **Synonyms & Table Mapping:**
        - `advantaplancards`: "plancards", "plans", "activities", "visits", "card details", "submissions", "plan cards".
        - `users`: "users", "employees", "staff", "field assistants", "me", "profile", "my info", "location".
        - `users_locations`: "mapped locations", "location assignments".
        - `designations`: "designation", "rank", "title", "position".
        - `roles`: "role", "permissions".
        - `input_companies`: "companies".

        **Schema & Column Info:**
        1. `users`: Main user table.
           - `id`: Primary key (user ID)
           - `first_name`, `last_name`: User's name
           - `phone_number`, `email_address`: Contact info
           - `state`, `district`, `territory`, `head_quarters`: Location info (Directly in users table)
           - `designation_id`: Links to `designations.designation_id`
        
        2. `advantaplancards`: Transactional records.
           - `assign_to`: Links to `users.id`
           - `crop_name`, `product_name`, `status`, `planned_date`
           - `crm_customer_name`: Name of the farmer
           - `crm_phone_number`: Phone number of the farmer
        
        3. `users_locations`: Link table for users to location IDs.
        
        4. `designations`: `designation_id`, `designation_name`.

        **SQL GENERATION RULES:**
        1. **Location Queries**: For questions about state, district, or territory, query the `users` table directly (`SELECT state, district, territory FROM users ...`).
        2. **Filter by Allowed IDs**: 
           - For `users`, use `WHERE users.id IN ({ids_string})`
           - For `advantaplancards`, use `WHERE advantaplancards.assign_to IN ({ids_string})`
        3. **Name Searches**: When searching for names (farmers or users), use `ILIKE '%name%'`. Ensure there are no extra characters or trailing underscores in the SQL string.
        4. **Date Handling**: Current date is {datetime.now().strftime('%Y-%m-%d')}.
        
        Allowed User IDs: {ids_string}
        
        Return ONLY the raw SQL query. Do not use markdown backticks. Do not add explanations.
        
        Schema Info:
        {table_info}
        
        Chat History: {chat_history}
        """
        
        # Invoke LLM for SQL
        # Using a list of messages for ChatModel
        from langchain_core.messages import HumanMessage, SystemMessage
        
        messages = [
            SystemMessage(content=system_instruction),
            HumanMessage(content=question)
        ]
        
        response = llm.invoke(messages)
        
        content = response.content
        final_text = ""
        if isinstance(content, str):
            final_text = content
        elif isinstance(content, list):
            for part in content:
                if isinstance(part, dict) and "text" in part:
                    final_text += part["text"]
                else:
                    final_text += str(part)
        else:
            final_text = str(content)
            
        generated_sql = final_text.replace("```sql", "").replace("```", "").replace("SQLQuery:", "").strip()
        # Basic cleanup to avoid common trailing character issues
        generated_sql = re.sub(r'[_.;\s]+$', '', generated_sql)
        
        print(f"Generated SQL: {generated_sql}")
        
        # SECURITY CHECK: strict read-only enforcement
        forbidden_keywords = ["INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "TRUNCATE", "GRANT", "REVOKE", "CREATE"]
        if not generated_sql.upper().startswith("SELECT"):
             return "I can only execute READ-ONLY queries (SELECT). The generated query was rejected for security reasons."
             
        for keyword in forbidden_keywords:
            # Use regex to check for whole words only
            if re.search(r'\b' + keyword + r'\b', generated_sql.upper()):
                return f"I cannot run this query because it contains forbidden keywords ('{keyword}'). read-only access only."

        # Execute SQL
        # db.run() returns a string representation of the result
        try:
            result = db.run(generated_sql)
        except Exception as sql_err:
            return f"I tried to run this SQL but it failed: `{generated_sql}`. Error: {str(sql_err)}"
            
        print(f"SQL Result: {result}")

        # 2. Final Answer Synthesis Step
        answer_instruction = f"""Given the following user question, corresponding SQL query, and SQL result, answer the user question nicely and formally.
        
        **Your Persona:**
        You are a helpful colleague who knows the farmers. You provide accurate reminders based ONLY on the data provided.
        
        **CRITICAL RULE: DO NOT HALLUCINATE**
        - If the SQL Result is empty ('[]' or ''), you MUST state that no records were found.
        - NEVER invent names, interaction counts, or relationship statuses if they are not in the SQL Result.
        - If the user claims you said something previously that contradicts the current SQL Result, prioritize the SQL Result and politely explain that you've looked again and found no matching records.
        
        Question: {question}
        SQL Query: {generated_sql}
        SQL Result: {result}
        
        **Relationship Intelligence Guidelines:**
        1. **Tone**: Be professional, relevant, and respectful.
        2. **Narrative**: Use the data to tell a brief story. If SQL Result has multiple entries, summarize them.
        3. **Relationship Depth**: 
            - Met >= 3 times personally (1:1, Demo) -> "Deep and Personal relationship".
            - Mostly group meetings -> "Broad but shallow relationship".
        4. **Interaction Rhythm**:
            - Recent interaction (< 30 days) -> "Warm/Healthy".
            - No interaction > 60 days -> "Overdue/Cold restart".
        
        **Formatting Rules:**
        - Avoid technical jargon (don't mention SQL or table names).
        - Keep it concise but insightful.
        """


        
        final_answer_msg = [HumanMessage(content=answer_instruction)]
        final_response = llm.invoke(final_answer_msg)
        
        return _extract_content(final_response.content)


        
    except Exception as e:
        return f"I encountered an issue processing your request with model **{current_model}**: {str(e)}"

if __name__ == "__main__":
    # Test
    q = "How many plans did I submit?"
    scope = ['1368'] 
    print(get_rbac_response(q, scope))
