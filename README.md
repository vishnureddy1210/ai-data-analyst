# AI Data Analyst 🤖📊

An interactive, AI-powered conversational data analyst built with **Streamlit**, **Pandas**, **Plotly**, and **Groq LLMs**. Upload any CSV dataset and ask questions in plain English to get instant answers, summary tables, generated Python/Pandas code, and interactive Plotly visualizations.

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://vishnureddy1210-ai-data-analyst-app-qv8rfp.streamlit.app/)

**Live Demo:** [https://vishnureddy1210-ai-data-analyst-app-qv8rfp.streamlit.app/](https://vishnureddy1210-ai-data-analyst-app-qv8rfp.streamlit.app/)

---

## 🌟 Key Features

- **Natural-Language Data Queries:** Ask questions in plain English (e.g., *"Group by city, sum total_sales"* or *"Top 5 products by quantity"*).
- **Multi-Model Selection:** Switch between Groq-hosted LLMs in the sidebar:
  - `openai/gpt-oss-120b`
  - `qwen/qwen3.8-27b`
  - `openai/gpt-oss-20b`
- **Smart Data Profiling:** Automatically displays row count, column count, missing-value count, column schema pills with data types, and a live 5-row preview upon upload.
- **Quick-Question Chips:** Dynamically generates up to 4 one-click starter questions tailored to your dataset's numeric and categorical columns.
- **Interactive Outputs:** Renders scalar metrics, DataFrames/Series (up to 50 rows), and interactive Plotly charts (`plotly.express` / `plotly.graph_objects`).
- **Transparent Execution:** Toggle **Show generated code** in the sidebar to inspect the exact Python/Pandas code produced for each query, or reset/clear your session anytime.

---

## ⚙️ How It Works

```mermaid
graph TD
    A[Upload CSV] --> B[Parse Data & Extract Schema]
    B --> C[User Asks Question]
    C --> D[Groq LLM Generates Python/Pandas Code]
    D --> E[Execute Code on Copied DataFrame]
    E --> F[Render Code + Scalar / Table / Plotly Chart]
```

1. **Upload:** Upload a `.csv` file, which is loaded into a Pandas DataFrame.
2. **Schema Extraction:** The app extracts column names, data types, dataset shape, and up to 3 sample values per column as context for the LLM.
3. **Code Generation:** The selected Groq model translates your question into executable Python/Pandas/Plotly code (`temperature=0.1`).
4. **Execution:** The generated code runs locally against a copy of your DataFrame (`df.copy()`) with `pd`, `px`, `go`, `io`, and `json` available.
5. **Rendering:** Results are displayed in the chat thread as a formatted scalar value, an interactive table, or an interactive Plotly figure.

---

## 🚀 Quick Start

### 1. Prerequisites
- Python 3.11 or higher
- A Groq API key from the [Groq Console](https://console.groq.com/)

### 2. Clone the Repository
```bash
git clone https://github.com/vishnureddy1210/ai-data-analyst.git
cd ai-data-analyst
```

### 3. Create & Activate a Virtual Environment
```bash
python -m venv venv
```

- **Windows (PowerShell / CMD):**
  ```powershell
  .\venv\Scripts\activate
  ```
- **macOS / Linux:**
  ```bash
  source venv/bin/activate
  ```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

Core dependencies in [`requirements.txt`](requirements.txt):
- `streamlit>=1.35.0`
- `pandas>=2.0.0`
- `plotly>=5.18.0`
- `groq>=0.9.0`

### 5. Configure Your Groq API Key
The app checks for `GROQ_API_KEY` in the following order:
1. Streamlit secrets (`.streamlit/secrets.toml` or Streamlit Cloud secrets)
2. Environment variable (`GROQ_API_KEY`)
3. Root `secrets.toml` or `.env` file

For local development, create a `.env` file in the project root:
```env
GROQ_API_KEY=your-groq-api-key-here
```
Or create `secrets.toml` (or `.streamlit/secrets.toml`):
```toml
GROQ_API_KEY = "your-groq-api-key-here"
```

### 6. Run the Application
```bash
streamlit run app.py
```

---

## 🧪 Try It with the Sample Dataset

A sample dataset [`sample_sales.csv`](sample_sales.csv) (30 sales records with columns `order_id`, `date`, `product`, `category`, `quantity`, `unit_price`, `total_sales`, `city`, and `salesperson`) is included in the repository. Upload it in the app and try prompts like:
- *"What is the total sales by city?"*
- *"Plot total_sales by product as a bar chart"*
- *"Which salesperson generated the highest revenue?"*
- *"Show the correlation between quantity and total_sales"*

---

## 📂 Project Structure

```text
├── .streamlit/
│   └── config.toml     # Light theme configuration
├── .gitignore          # Ignores venv, caches, IDE files, .env, and secrets.toml
├── app.py              # Main Streamlit application and Groq query runner
├── requirements.txt    # Python package dependencies
├── sample_sales.csv    # Sample sales dataset for one-click testing
├── screenshots/        # Directory for app screenshots
└── README.md           # Project documentation
```
