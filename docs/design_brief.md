# Design Brief - AI Sales & Inventory Copilot

## 1. Problem Framing
Currently, FMCG business leaders are dependent on business analysts to write SQL, build spreadsheets, and compile PowerPoint slides to answer simple retail performance questions. This creates a bottleneck, delaying time-to-decision. 

The **AI Sales & Inventory Copilot** democratizes this data by providing a conversational dashboard where executives can query retail databases directly in natural language and receive business summaries, interactive charts, and logistics warnings.

---

## 2. System Architecture

```mermaid
graph TD
    User([Business Executive]) <-->|Natural Language Queries| FE[React / Tailwind Frontend]
    FE <-->|REST API JSON| BE[FastAPI Backend]
    BE <-->|API Prompt & History| LLM[Gemini API]
    BE <-->|Read-Only SQL Queries| DB[(PostgreSQL / SQLite Database)]
```

### Architectural Decisions
1. **Frontend-Agnostic Charting**: The backend utilizes the Gemini LLM to analyze query output and generate a Plotly config JSON. The frontend uses a generic `ChartRenderer` wrapper that maps the raw records onto the axes specified by the LLM. This prevents hardcoding charts and allows the copilot to display any visual representation dynamically.
2. **Contextual Memory**: Conversational memory resolves pronouns (e.g., "Compare them in the South region"). We serialize recent chat history and prepend it to the system instructions.
3. **Database Fallback**: To support seamless local setup without local database installations, the backend checks for `DATABASE_URL`. If not set, it boots a local SQLite connection and auto-creates schema and tables.

---

## 3. Database ER Diagram

```mermaid
erDiagram
    products ||--o{ sales : "has sales records"
    products ||--o{ inventory : "tracks stock"
    products ||--o{ campaigns : "promoted by"
    stores ||--o{ sales : "registers transactions"
    stores ||--o{ inventory : "maintains counts"

    products {
        string product_id PK
        string product_name
        string brand
        string category
        string sub_category
        int pack_size_ml
        decimal unit_price
    }

    stores {
        string store_id PK
        string store_name
        string city
        string region
        string store_format
    }

    sales {
        int sales_id PK
        date week_start_date
        string product_id FK
        string store_id FK
        int units_sold
        decimal revenue
        boolean promotion_flag
        string promotion_type
        decimal discount_pct
    }

    inventory {
        int inventory_id PK
        date week_start_date
        string product_id FK
        string store_id FK
        int opening_stock
        int units_received
        int units_sold
        int closing_stock
        boolean stockout_flag
    }

    campaigns {
        string campaign_id PK
        string product_id FK
        string campaign_name
        decimal spend
        int impressions
        int clicks
        int conversions
        decimal attributed_sales
    }
```

---

## 4. Key Constraints & Trade-Offs

| Decision | Trade-Off | Mitigation |
| :--- | :--- | :--- |
| **Raw SQL Execution** | High risk of SQL injection if write commands (`DROP`, `DELETE`, `UPDATE`) are executed. | 1. In production, connect the backend via a read-only database user credentials.<br>2. Prompt engineering explicitly restricts output to `SELECT` queries. |
| **Token Usage & Volume** | Passing large database outputs in the prompt will hit LLM rate limits and slow down latency. | The backend serializes and truncates query results to the top 50 records before sending them to the insight generator. |
| **Weekly Temporal Granularity** | Retail operates daily, but synthetic data is weekly. | Simulates supply chain orders and promotions week-to-week to maintain realistic macro-trends (e.g., promotional spikes). |
