# AI Data Analyst 🤖📊

An interactive, AI-powered conversational data analyst chatbot built using **Streamlit**, **Pandas**, and **Groq LLMs**. Upload any CSV dataset and ask questions in plain English—receive instant insights, summary statistics, data tables, and dynamic Plotly visualizations.

---

## 📸 Screenshots

### Data Upload & Schema View
![Upload CSV, view schema, column types, row/column counts, and a live data preview](screenshots/upload-schema.png)

### Conversational Query & Results
![Ask questions in plain English and get instant code, tables, and statistical summaries](screenshots/conversation-results.png)

---

## 🌟 Key Features

- **Conversational Queries:** Ask complex questions about your data (e.g., *"What is the correlation between age and test scores?"* or *"Group by city and sum the sales revenue"*).
- **Multi-Model Support:** Choose between state-of-the-art open-source LLMs hosted on Groq (`llama-3.3-70b-versatile`, `llama-3.1-8b-instant`, `gemma2-9b-it`).
- **Dynamic Visualizations:** Generates rich, interactive Plotly charts (bar charts, scatter plots, pie charts, histograms) on the fly based on your queries.
- **Smart Data Profiling:** Automatically displays columns, data types, missing value warnings, and a preview of the dataset.
- **Quick-Question Suggestions:** Context-aware suggestion chips generated dynamically based on your dataset's columns.
- **Transparent Execution:** View the Python/Pandas code written by the AI to retrieve your results.

---

## ⚙️ How It Works

```mermaid
graph TD
    A[Upload CSV] --> B[Parse Data & Extract Schema]
    B --> C[User Asks Question]
    C --> D[Groq LLM Generates Pandas Code]
    D --> E[Executes Python Code Safely in Memory]
    E --> F[Display Code + Table/Scalar/Plotly Chart]
```

1. **Upload:** You upload a CSV file which is read into a Pandas DataFrame.
2. **Contextualization:** The application extracts the schema (column names, types, and sample data) to construct a prompt.
3. **Generation:** The selected Groq LLM translates your plain English query into executable Python/Pandas code.
4. **Execution:** The app runs the generated code locally on a copied instance of your DataFrame.
5. **Response:** The results—whether they are dataframes, summary metrics, or Plotly charts—are instantly rendered in the chat window.

---

## 🚀 Quick Start

### 1. Prerequisites
- Python 3.11 or higher
- A Groq API Key (Get one from the [Groq Console](https://console.groq.com/))

### 2. Clone the Repository
```bash
git clone https://github.com/vishnureddy1210/ai-data-analyst.git
cd ai-data-analyst
```

### 3. Set Up a Virtual Environment
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows (Command Prompt/PowerShell):
.\venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

### 5. Add Your API Key
Create a `secrets.toml` file in the root directory (or inside a `.streamlit/` folder) and add your Groq API key:
```toml
GROQ_API_KEY = "your-groq-api-key-here"
```
*Alternatively, you can create a `.env` file in the root directory:*
```env
GROQ_API_KEY=your-groq-api-key-here
```

### 6. Run the Application
```bash
streamlit run app.py
```

---

## 📂 Project Structure

```text
├── .gitignore          # Files ignored by Git (venv, API keys, etc.)
├── app.py              # Main Streamlit application
├── requirements.txt    # Project dependencies
├── secrets.toml        # Streamlit secrets (local only, ignored by Git)
├── sample_sales.csv    # Sample dataset for testing
├── screenshots/        # App screenshots for README
│   ├── upload-schema.png
│   └── conversation-results.png
└── README.md           # Project documentation
```

---

## 🛡️ License

Distributed under the MIT License. See `LICENSE` for more information.
