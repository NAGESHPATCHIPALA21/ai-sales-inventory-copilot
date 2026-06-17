import os
import json
import logging
from typing import List, Dict, Any, Tuple, Optional
import google.generativeai as genai
from .config import settings
from .schemas import ChatMessage

logger = logging.getLogger("backend.llm")

# Configure Gemini
if settings.GEMINI_API_KEY:
    genai.configure(api_key=settings.GEMINI_API_KEY)
    logger.info("Gemini API configured successfully.")
else:
    logger.warning("GEMINI_API_KEY not found in environment. Running in heuristic/mock fallback mode.")

SCHEMA_DESCRIPTION = """
We have a database with 5 tables:

1. products (
    product_id VARCHAR(10) PRIMARY KEY,
    product_name VARCHAR(100) NOT NULL,
    brand VARCHAR(50) NOT NULL,
    category VARCHAR(50) NOT NULL,
    sub_category VARCHAR(50) NOT NULL,
    pack_size_ml INT NOT NULL,
    unit_price DECIMAL(10, 2) NOT NULL
)
Categories: Carbonated Drinks, Juice, Water, Energy Drinks, Dairy Drinks

2. stores (
    store_id VARCHAR(10) PRIMARY KEY,
    store_name VARCHAR(100) NOT NULL,
    city VARCHAR(50) NOT NULL,
    region VARCHAR(50) NOT NULL, -- North, South, East, West
    store_format VARCHAR(50) NOT NULL -- Supermarket, Hypermarket, Convenience, Wholesale
)

3. sales (
    sales_id INT PRIMARY KEY,
    week_start_date DATE NOT NULL,
    product_id VARCHAR(10) REFERENCES products(product_id),
    store_id VARCHAR(10) REFERENCES stores(store_id),
    units_sold INT NOT NULL,
    revenue DECIMAL(12, 2) NOT NULL,
    promotion_flag BOOLEAN NOT NULL,
    promotion_type VARCHAR(50), -- BOGO, Price Cut, Bundle, Display Feature, None
    discount_pct DECIMAL(5, 2)
)

4. inventory (
    inventory_id INT PRIMARY KEY,
    week_start_date DATE NOT NULL,
    product_id VARCHAR(10) REFERENCES products(product_id),
    store_id VARCHAR(10) REFERENCES stores(store_id),
    opening_stock INT NOT NULL,
    units_received INT NOT NULL,
    units_sold INT NOT NULL,
    closing_stock INT NOT NULL,
    stockout_flag BOOLEAN NOT NULL
)

5. campaigns (
    campaign_id VARCHAR(10) PRIMARY KEY,
    product_id VARCHAR(10) REFERENCES products(product_id),
    campaign_name VARCHAR(150) NOT NULL,
    spend DECIMAL(12, 2) NOT NULL,
    impressions INT NOT NULL,
    clicks INT NOT NULL,
    conversions INT NOT NULL,
    attributed_sales DECIMAL(12, 2) NOT NULL
)

Common fields for joins:
- product_id connects sales, inventory, campaigns, products
- store_id connects sales, inventory, stores
- week_start_date is shared between sales and inventory (weekly logs)
"""

SQL_SYSTEM_PROMPT = f"""
You are a senior data analyst. Convert the user's natural language question into a clean, syntactically correct SQL query for our database.
{SCHEMA_DESCRIPTION}

Rules:
1. Write query compatible with standard SQL (must run on PostgreSQL and SQLite).
2. Avoid PostgreSQL-specific functions if a standard equivalent exists (e.g. use LOWER(x) LIKE LOWER(y) instead of ILIKE).
3. Do NOT use markdown code blocks like ```sql ... ``` in the JSON. Return only a valid JSON object.
4. The JSON object must contain exactly two fields:
   - "sql": the raw SQL query string. Do not include newlines or tabs inside the string unless necessary, keep it clean.
   - "explanation": a 1-sentence explanation of what the query calculates.
5. If the user asks for anything other than analytical questions, return a SQL query that queries products or stores or a message explaining you can only write SQL.
6. Use the provided conversation history to resolve pronouns like "them", "those stores", "the previous region".
7. Never select columns that do not exist. Always use appropriate joins (e.g., join sales with products on product_id to filter by category or name).

JSON Format:
{{
  "sql": "SELECT ...",
  "explanation": "Brief explanation of query"
}}
"""

INSIGHT_SYSTEM_PROMPT = """
You are a senior beverage retail consultant. Analyze the SQL query, user request, and raw query output.
Generate a professional analysis.

Rules:
1. Convert technical facts to executive statements (Executive Summary). E.g. instead of "Revenue increased by 18%", use "Revenue growth suggests promotional activity is successfully driving customer demand in the South region."
2. Provide a list of key findings, trends, and business implications (Insights).
3. Suggest concrete recommendations based on the data.
4. Create a schema for a Plotly chart that best visualizes this data. If no chart makes sense, set chart_config to null.
5. Do NOT include markdown code blocks. Return only a JSON object.

JSON Format:
{
  "executive_summary": "Executive statement summarizing the findings in business language...",
  "insights": [
    "Insight 1 (Finding + Trend)",
    "Insight 2 (Implication)"
  ],
  "chart_config": {
    "chart_type": "bar", // bar, line, pie, scatter, area
    "title": "Title of the chart",
    "x_column": "name of column in data for x-axis",
    "y_columns": ["list", "of", "numeric", "columns", "in", "data"],
    "x_label": "X axis label",
    "y_label": "Y axis label"
  }
}
"""

def clean_json_response(text: str) -> str:
    """Removes markdown wrappers (```json ... ```) from LLM output if present."""
    text = text.strip()
    if text.startswith("```json"):
        text = text[7:]
    elif text.startswith("```"):
        text = text[3:]
    if text.endswith("```"):
        text = text[:-3]
    return text.strip()

def nl_to_sql_fallback(message: str) -> Tuple[str, str]:
    """Simple heuristic fallback to generate SQL if Gemini API Key is missing or fails."""
    msg_lower = message.lower()
    
    # 1. Total sales/revenue
    if "revenue" in msg_lower or "sales" in msg_lower or "sales growth" in msg_lower:
        if "category" in msg_lower:
            return (
                "SELECT p.category, SUM(s.revenue) as total_revenue, SUM(s.units_sold) as total_units FROM sales s JOIN products p ON s.product_id = p.product_id GROUP BY p.category ORDER BY total_revenue DESC LIMIT 5;",
                "Querying total revenue and units sold grouped by product category."
            )
        if "region" in msg_lower:
            return (
                "SELECT st.region, SUM(s.revenue) as total_revenue, SUM(s.units_sold) as total_units FROM sales s JOIN stores st ON s.store_id = st.store_id GROUP BY st.region ORDER BY total_revenue DESC;",
                "Querying total revenue and units sold grouped by store region."
            )
        if "promotion" in msg_lower or "promo" in msg_lower:
            return (
                "SELECT s.promotion_type, SUM(s.revenue) as total_revenue, AVG(s.discount_pct) as avg_discount FROM sales s WHERE s.promotion_flag = 1 GROUP BY s.promotion_type ORDER BY total_revenue DESC;",
                "Querying promotional performance by promotion type."
            )
        # Default top products
        return (
            "SELECT p.product_name, SUM(s.revenue) as total_revenue, SUM(s.units_sold) as total_units FROM sales s JOIN products p ON s.product_id = p.product_id GROUP BY p.product_name ORDER BY total_revenue DESC LIMIT 5;",
            "Querying top 5 products by total sales revenue."
        )
        
    # 2. Inventory / stockout
    if "inventory" in msg_lower or "stockout" in msg_lower or "stock" in msg_lower:
        if "risk" in msg_lower or "low" in msg_lower:
            return (
                "SELECT p.product_name, st.store_name, i.closing_stock, i.units_sold FROM inventory i JOIN products p ON i.product_id = p.product_id JOIN stores st ON i.store_id = st.store_id WHERE i.closing_stock < 10 ORDER BY i.closing_stock ASC LIMIT 10;",
                "Querying items with critical stock levels (under 10 units in closing stock)."
            )
        return (
            "SELECT p.product_name, COUNT(i.inventory_id) as stockout_weeks FROM inventory i JOIN products p ON i.product_id = p.product_id WHERE i.stockout_flag = 1 GROUP BY p.product_name ORDER BY stockout_weeks DESC LIMIT 5;",
            "Querying top products facing stockouts."
        )

    # 3. Campaign / ROI
    if "campaign" in msg_lower or "roi" in msg_lower:
        return (
            "SELECT c.campaign_name, p.product_name, c.spend, c.attributed_sales, (c.attributed_sales / c.spend) as roi FROM campaigns c JOIN products p ON c.product_id = p.product_id ORDER BY roi DESC;",
            "Querying marketing campaign ROI performance (attributed sales divided by spend)."
        )

    # Generic fallback: list products
    return (
        "SELECT product_id, product_name, category, unit_price FROM products LIMIT 10;",
        "Listing first 10 products from product catalog."
    )

def generate_insights_fallback(message: str, sql: str, results: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Heuristic insights generator if Gemini key is missing or fails."""
    # Build a simple executive summary and key points based on the SQL query results
    if not results:
        return {
            "executive_summary": "No matching records were found in the database. Consider broadening your filters or checking dates.",
            "insights": ["The database query returned zero rows.", "Ensure items exist for the requested date ranges or locations."],
            "chart_config": None
        }
        
    cols = list(results[0].keys())
    
    # Check if we have product name and revenue
    x_col = cols[0]
    # Find numeric column for Y axis
    y_cols = []
    for col in cols:
        if col != x_col and isinstance(results[0][col], (int, float)):
            y_cols.append(col)
            
    chart_config = None
    if y_cols:
        chart_config = {
            "chart_type": "bar" if "name" in x_col or "category" in x_col or "region" in x_col else "line",
            "title": f"Comparison by {x_col.replace('_', ' ').title()}",
            "x_column": x_col,
            "y_columns": y_cols[:2], # Limit to top 2 numeric columns
            "x_label": x_col.replace('_', ' ').title(),
            "y_label": y_cols[0].replace('_', ' ').title()
        }

    exec_summary = "A query was executed on the FMCG business database, revealing clear distribution patterns. "
    insights = []
    
    # Try to extract interesting info
    first_row = results[0]
    last_row = results[-1]
    
    if len(results) > 1:
        insights.append(f"Leader: '{first_row[x_col]}' leads this segment with value {first_row[y_cols[0]] if y_cols else 'N/A'}.")
        insights.append(f"Trailing: '{last_row[x_col]}' ranks lowest in the query list.")
    else:
        insights.append(f"Single point of data retrieved: {first_row[x_col]} has {first_row[y_cols[0]] if y_cols else 'N/A'}.")
        
    insights.append("Recommendation: Run a deeper weekly promotion check to align production volume with top-performing regions.")

    return {
        "executive_summary": exec_summary + f"The top performing record is {first_row[x_col]}.",
        "insights": insights,
        "chart_config": chart_config
    }

def generate_sql(message: str, history: List[ChatMessage]) -> Tuple[str, str]:
    """Converts natural language user query into executable SQL."""
    if not settings.GEMINI_API_KEY:
        logger.info("Using fallback SQL parser (No API Key).")
        return nl_to_sql_fallback(message)
        
    try:
        # Build chat context string
        context_str = ""
        for h in history:
            context_str += f"{h.role.upper()}: {h.content}\n"
            
        prompt = f"""
Conversation History:
{context_str}

User Prompt to translate: "{message}"
"""
        model = genai.GenerativeModel(
            model_name="gemini-1.5-flash",
            system_instruction=SQL_SYSTEM_PROMPT
        )
        
        response = model.generate_content(prompt)
        cleaned_text = clean_json_response(response.text)
        
        # Parse JSON
        data = json.loads(cleaned_text)
        sql = data.get("sql", "").strip()
        explanation = data.get("explanation", "")
        
        # Strip final semicolon or backslashes if model added them incorrectly
        if sql.endswith(";"):
            # keep it, SQLAlchemy executes with or without
            pass
            
        logger.info(f"Gemini SQL generated: {sql}")
        return sql, explanation
        
    except Exception as e:
        logger.error(f"Error calling Gemini for SQL generation: {e}. Falling back to heuristics.")
        return nl_to_sql_fallback(message)

def generate_insights(message: str, sql: str, results: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Generates executive summaries, insights, recommendations, and chart configurations."""
    if not settings.GEMINI_API_KEY:
        logger.info("Using fallback Insight generator (No API Key).")
        return generate_insights_fallback(message, sql, results)
        
    try:
        # Limit result size sent to LLM to prevent token blowouts
        serialized_results = json.dumps(results[:50], default=str)
        
        prompt = f"""
User Question: "{message}"
Executed SQL: {sql}

Result Rows (first 50 shown):
{serialized_results}
"""
        model = genai.GenerativeModel(
            model_name="gemini-1.5-flash",
            system_instruction=INSIGHT_SYSTEM_PROMPT
        )
        
        response = model.generate_content(prompt)
        cleaned_text = clean_json_response(response.text)
        
        # Parse JSON
        data = json.loads(cleaned_text)
        return {
            "executive_summary": data.get("executive_summary", "Analysis completed successfully."),
            "insights": data.get("insights", ["Data shows consistent sales operations."]),
            "chart_config": data.get("chart_config", None)
        }
        
    except Exception as e:
        logger.error(f"Error calling Gemini for insights: {e}. Falling back to heuristics.")
        return generate_insights_fallback(message, sql, results)
