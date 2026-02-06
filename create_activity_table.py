from db_connection import get_sqlalchemy_engine
from sqlalchemy import text

engine = get_sqlalchemy_engine()

create_table_query = text("""
CREATE TABLE IF NOT EXISTS public.activity (
    activity_id BIGINT PRIMARY KEY,

    activity_name VARCHAR(255),
    company_id BIGINT,
    card_type VARCHAR(50),
    key_value VARCHAR(50),
    icon_url VARCHAR(250),
    status VARCHAR(10),
    channel_value VARCHAR(25),
    channel_key VARCHAR(25),
    activity_coins VARCHAR(100),
    star_value VARCHAR(100),
    coins_name VARCHAR(23),
    created_date2 VARCHAR(255),
    updated_date TIMESTAMP WITH TIME ZONE,
    selected_dashboard VARCHAR(100),
    census VARCHAR(100),
    icon VARCHAR(100),
    season_enabled VARCHAR(100),
    single_export VARCHAR(100),
    demo_product_type VARCHAR(100),
    is_otp_enabled BOOLEAN,
    created_by BIGINT,
    created_date TIMESTAMP WITH TIME ZONE,
    monthly_target VARCHAR(10),
    other_language JSONB
);
""")

with engine.connect() as conn:
    conn.execute(create_table_query)
    conn.commit()
    print("✅ Table 'activity' created successfully.")
