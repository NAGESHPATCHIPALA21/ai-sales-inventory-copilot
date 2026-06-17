# Reflection Report - AI Sales & Inventory Copilot

## 1. Lessons Learned

### System Integration
* **Schema Clarity is Paramount**: The quality of LLM-generated SQL is highly sensitive to the clarity of the database structure. Documenting table schemas directly inside the system instruction ensures high accuracy.
* **Agnostic Dashboard Rendering**: Decoupling the visual config from the frontend code was a significant win. By asking the LLM to output Plotly metadata (chart type, X/Y axes) along with the data, we created a single, generic chart component capable of rendering any dataset.
* **Development Workarounds on Windows**: Space and ampersand characters in folders (e.g. `AI Sales & Inventory Copilot`) frequently crash default npm shell command wrappers on Windows. Bypassing wrappers by calling `node node_modules/vite/bin/vite.js` resolved the environment execution issue.

---

## 2. Failure Points & Mitigations

### 1. Dialect Discrepancies (PostgreSQL vs SQLite)
* **Failure Mode**: The LLM frequently generated PostgreSQL-specific functions (e.g., `ILIKE` for case-insensitivity, `EXTRACT(MONTH FROM week_start_date)` or `DATE_PART`) which threw syntax errors when the app ran locally on SQLite.
* **Mitigation**: We updated the prompt instructions to restrict queries to standard, dialect-neutral SQL. For case-insensitive matches, the LLM is instructed to use standard `LOWER(column) LIKE LOWER('%query%')`.

### 2. Schema Hallucination
* **Failure Mode**: When asking questions about campaigns or stockouts, the LLM occasionally guessed column names (like `product_category` instead of `category` or `promo_type` instead of `promotion_type`).
* **Mitigation**: We embedded the exact DDL statements (`CREATE TABLE` blocks) into the LLM system prompt. Having concrete structure blocks eliminated hallucinated properties.

---

## 3. Version 2 Improvements

1. **Self-Healing SQL Loop**: Implement a retry handler on the `/api/chat` route. If executing the generated SQL throws a database error, the backend should catch the error message, feed the faulty SQL + the exception logs back to Gemini, and ask it to correct the syntax.
2. **Schema RAG (Retrieval-Augmented Generation)**: In enterprise production environments with hundreds of database tables, we cannot feed the entire DDL in the prompt. Version 2 will vectorize table definitions and retrieve only the schema context for the relevant tables using similarity search before writing SQL.
3. **Advanced Conversational Directives**: Allow the Copilot to compile multiple SQL statements and merge them (e.g., comparing promotional campaigns with inventory logs to see if stockouts during promotion weeks were higher).
