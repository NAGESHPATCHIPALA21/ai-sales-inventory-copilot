import logging
import decimal
import datetime
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import List, Dict, Any

from .config import settings
from .database import get_db, engine
from .models import Base
from .schemas import ChatRequest, ChatResponse, InventoryAlert, CampaignPerformance, DatabaseStatus
from . import llm

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("backend.main")

# Auto-create tables if they don't exist yet (especially for SQLite)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI Sales & Inventory Copilot API",
    description="Backend service providing conversational BI capabilities over synthetic FMCG beverage databases.",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict this to the specific frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def serialize_value(val: Any) -> Any:
    """Helper to convert database return values to JSON-serializable types."""
    if isinstance(val, decimal.Decimal):
        return float(val)
    elif isinstance(val, (datetime.date, datetime.datetime)):
        return val.isoformat()
    return val

@app.get("/api/health")
def health_check():
    return {"status": "healthy", "timestamp": datetime.datetime.utcnow().isoformat()}

@app.post("/api/chat", response_model=ChatResponse)
def chat_endpoint(request: ChatRequest, db: Session = Depends(get_db)):
    """
    Conversational NL-to-SQL endpoint. 
    1. Generates SQL from user message and history.
    2. Executes SQL against the target database.
    3. Generates executive summary and insights from data using Gemini.
    """
    logger.info(f"Received user query: {request.message}")
    
    # Generate SQL
    try:
        sql_query, explanation = llm.generate_sql(request.message, request.history)
    except Exception as e:
        logger.error(f"Failed to generate SQL: {e}")
        return ChatResponse(
            success=False,
            error=f"Error generating SQL structure: {str(e)}"
        )
        
    if not sql_query or len(sql_query.strip()) == 0:
        return ChatResponse(
            success=False,
            error="Could not convert query into SQL. Please try phrasing it differently."
        )

    # Execute SQL
    try:
        logger.info(f"Executing SQL: {sql_query}")
        result = db.execute(text(sql_query))
        
        # Parse rows to lists of dicts
        columns = list(result.keys())
        raw_rows = result.fetchall()
        
        results_dict = []
        for row in raw_rows:
            results_dict.append(dict(zip(columns, [serialize_value(x) for x in row])))
            
        logger.info(f"Query executed successfully, returned {len(results_dict)} rows.")
        
    except Exception as e:
        logger.error(f"Database execution error: {e}")
        return ChatResponse(
            success=False,
            sql_query=sql_query,
            explanation=explanation,
            error=f"Database execution error: {str(e)}"
        )

    # Generate insights and chart setup
    try:
        insights_data = llm.generate_insights(request.message, sql_query, results_dict)
    except Exception as e:
        logger.error(f"Error generating insights: {e}")
        insights_data = {
            "executive_summary": "Query executed successfully, but insights could not be parsed.",
            "insights": ["Failed to evaluate LLM insights."],
            "chart_config": None
        }

    return ChatResponse(
        success=True,
        sql_query=sql_query,
        explanation=explanation,
        raw_results=results_dict,
        chart_config=insights_data.get("chart_config"),
        insights=insights_data.get("insights"),
        executive_summary=insights_data.get("executive_summary")
    )

@app.get("/api/inventory-alerts", response_model=List[InventoryAlert])
def get_inventory_alerts(db: Session = Depends(get_db)):
    """
    Scans the latest week's inventory data to detect stockouts or critical low-stock items.
    """
    try:
        # Find latest week date in database
        latest_week_query = db.execute(text("SELECT MAX(week_start_date) FROM inventory")).fetchone()
        latest_week = latest_week_query[0] if latest_week_query else None
        
        if not latest_week:
            return []
            
        # Parse date if string
        if isinstance(latest_week, str):
            # SQLite might return string
            latest_week_str = latest_week
        else:
            latest_week_str = latest_week.strftime("%Y-%m-%d")

        query = f"""
            SELECT 
                i.week_start_date,
                i.store_id, 
                st.store_name, 
                i.product_id, 
                p.product_name, 
                p.category, 
                i.closing_stock, 
                i.units_sold, 
                i.stockout_flag
            FROM inventory i
            JOIN products p ON i.product_id = p.product_id
            JOIN stores st ON i.store_id = st.store_id
            WHERE i.week_start_date = '{latest_week_str}'
              AND (i.stockout_flag = 1 OR i.stockout_flag = 'true' OR i.closing_stock < 15)
            ORDER BY i.stockout_flag DESC, i.closing_stock ASC
            LIMIT 50;
        """
        
        result = db.execute(text(query)).fetchall()
        alerts = []
        
        for row in result:
            week_date, store_id, store_name, product_id, product_name, category, closing_stock, units_sold, stockout_flag = row
            
            # Format date for display
            w_str = week_date if isinstance(week_date, str) else week_date.strftime("%Y-%m-%d")
            
            is_stockout = stockout_flag in [1, True, "true"] or closing_stock == 0
            status = "STOCKOUT" if is_stockout else "CRITICAL_LOW_STOCK"
            
            if is_stockout:
                reco = f"Urgent replenishment needed! Sales average {units_sold} units weekly. Recommend shipping at least {max(units_sold * 2, 50)} units immediately."
            else:
                reco = f"Low stock warning. closing stock is {closing_stock}. Sales velocity is {units_sold} units/week. Restock within 3 days."
                
            alerts.append(InventoryAlert(
                week_start_date=w_str,
                store_id=store_id,
                store_name=store_name,
                product_id=product_id,
                product_name=product_name,
                category=category,
                closing_stock=closing_stock,
                units_sold=units_sold,
                stockout_flag=is_stockout,
                status=status,
                recommendation=reco
            ))
            
        return alerts
    except Exception as e:
        logger.error(f"Error fetching inventory alerts: {e}")
        raise HTTPException(status_code=500, detail=f"Database query error: {str(e)}")

@app.get("/api/campaign-roi", response_model=List[CampaignPerformance])
def get_campaign_roi(db: Session = Depends(get_db)):
    """
    Computes ROI, CTR, and CVR for marketing campaigns.
    """
    try:
        query = """
            SELECT 
                c.campaign_id,
                c.campaign_name,
                p.product_name,
                c.spend,
                c.impressions,
                c.clicks,
                c.conversions,
                c.attributed_sales
            FROM campaigns c
            JOIN products p ON c.product_id = p.product_id
            ORDER BY (c.attributed_sales / c.spend) DESC;
        """
        result = db.execute(text(query)).fetchall()
        performance = []
        
        for row in result:
            c_id, c_name, p_name, spend, imps, clicks, convs, attr_sales = row
            
            # Convert decimal
            spend_f = float(spend)
            attr_sales_f = float(attr_sales)
            
            roi = round(attr_sales_f / spend_f, 2) if spend_f > 0 else 0.0
            ctr = round((clicks / imps) * 100, 2) if imps > 0 else 0.0
            cvr = round((convs / clicks) * 100, 2) if clicks > 0 else 0.0
            
            performance.append(CampaignPerformance(
                campaign_id=c_id,
                campaign_name=c_name,
                product_name=p_name,
                spend=spend_f,
                impressions=imps,
                clicks=clicks,
                conversions=convs,
                attributed_sales=attr_sales_f,
                roi=roi,
                ctr_pct=ctr,
                cvr_pct=cvr
            ))
        return performance
    except Exception as e:
        logger.error(f"Error fetching campaign performance: {e}")
        raise HTTPException(status_code=500, detail=f"Database query error: {str(e)}")

@app.get("/api/database-status", response_model=DatabaseStatus)
def get_database_status(db: Session = Depends(get_db)):
    """
    Returns diagnostic counts of rows in each key business table.
    """
    try:
        db_type = "PostgreSQL" if settings.DATABASE_URL.startswith("postgresql") else "SQLite"
        
        counts = {}
        for table in ["products", "stores", "sales", "inventory", "campaigns"]:
            try:
                row = db.execute(text(f"SELECT COUNT(*) FROM {table}")).fetchone()
                counts[table] = row[0] if row else 0
            except Exception:
                counts[table] = -1 # Table missing or query error
                
        return DatabaseStatus(
            status="connected",
            db_type=db_type,
            table_counts=counts
        )
    except Exception as e:
        logger.error(f"Database status diagnostics error: {e}")
        return DatabaseStatus(
            status="error",
            db_type="Unknown",
            table_counts={}
        )
