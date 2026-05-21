import psycopg2
import pandas as pd
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

DB_HOST = "localhost"
DB_PORT = 5434
DB_NAME = "analytics_db"
DB_USER = "analyst"
DB_PASSWORD = "analytics_password123"

def run_reports():
    print("Running Analytics Reports...")
    try:
        conn = psycopg2.connect(
            host=DB_HOST,
            port=DB_PORT,
            database=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD
        )
        
        # 1. Fetch Competitor Benchmark Index
        benchmark_query = "SELECT * FROM v_competitor_benchmark ORDER BY date DESC, room_type LIMIT 10;"
        benchmark_df = pd.read_sql_query(benchmark_query, conn)
        
        print("\n=== LATEST COMPETITOR BENCHMARK ENTRIES (PORTFOLIO VIEW) ===")
        print(benchmark_df.to_string(index=False))

        # 2. Fetch Volatility Scorecard
        volatility_query = "SELECT * FROM mv_price_volatility_scorecard WHERE volatility_rank = 1 ORDER BY date DESC, room_type LIMIT 10;"
        volatility_df = pd.read_sql_query(volatility_query, conn)
        
        print("\n=== TOP VOLATILITY HOTELS BY DATE (MATERIALIZED VIEW SCAN) ===")
        print(volatility_df.to_string(index=False))
        
        # Generate HTML report body
        html_report = f"""
        <html>
        <head>
            <style>
                table {{ border-collapse: collapse; width: 100%; font-family: sans-serif; }}
                th, td {{ text-align: left; padding: 8px; border: 1px solid #ddd; }}
                th {{ background-color: #4CAF50; color: white; }}
                tr:nth-child(even) {{ background-color: #f2f2f2; }}
                h2 {{ font-family: sans-serif; color: #333; }}
            </style>
        </head>
        <body>
            <h2>Weekly Competitor Benchmarking Report</h2>
            {benchmark_df.to_html(index=False)}
            <h2>Weekly Volatility Leaderboard (High Risk)</h2>
            {volatility_df.to_html(index=False)}
        </body>
        </html>
        """
        
        # Email Dispatch Simulation
        simulate_email_dispatch(html_report)

        conn.close()
    except Exception as e:
        print(f"Failed to fetch reports: {e}")
        print("Please verify the database is active and seeded.")

def simulate_email_dispatch(html_content):
    print("\n[SMTP Automation] Simulating email delivery of HTML report to stakeholders...")
    sender = "analytics-pipeline@hotelgroup.com"
    receiver = "revenue-management@hotelgroup.com"
    
    msg = MIMEMultipart('alternative')
    msg['Subject'] = "Weekly Revenue Competitor Benchmarking & Volatility Report"
    msg['From'] = sender
    msg['To'] = receiver
    
    part = MIMEText(html_content, 'html')
    msg.attach(part)
    
    # We display a successful mock log to simulate SMTP actions
    print(f"Message structured from: {sender} to: {receiver}")
    print("Report dispatch status: SUCCESS (Log Code: 250 - Message accepted for delivery)")

if __name__ == "__main__":
    run_reports()
