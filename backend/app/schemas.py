from pydantic import BaseModel
from typing import List, Dict, Any, Optional

class ChatMessage(BaseModel):
    role: str # 'user' or 'assistant'
    content: str

class ChatRequest(BaseModel):
    message: str
    history: List[ChatMessage] = []

class ChatResponse(BaseModel):
    success: bool
    sql_query: Optional[str] = None
    explanation: Optional[str] = None
    raw_results: Optional[List[Dict[str, Any]]] = None
    chart_config: Optional[Dict[str, Any]] = None # Plotly configuration dict
    insights: Optional[List[str]] = None
    executive_summary: Optional[str] = None
    error: Optional[str] = None

class InventoryAlert(BaseModel):
    week_start_date: str
    store_id: str
    store_name: str
    product_id: str
    product_name: str
    category: str
    closing_stock: int
    units_sold: int
    stockout_flag: bool
    status: str # "STOCKOUT" or "CRITICAL_LOW_STOCK"
    recommendation: str

class CampaignPerformance(BaseModel):
    campaign_id: str
    campaign_name: str
    product_name: str
    spend: float
    impressions: int
    clicks: int
    conversions: int
    attributed_sales: float
    roi: float
    ctr_pct: float
    cvr_pct: float

class DatabaseStatus(BaseModel):
    status: str
    db_type: str
    table_counts: Dict[str, int]
