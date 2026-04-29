# LEGO Investment Dashboard

A Streamlit application that scores LEGO sets as investment opportunities based on themes, retirement status, demand, and other factors.

## Features

- **Smart Scoring Model**: Weights multiple factors to identify promising investment sets
  - Retirement status (35%)
  - Demand/Popularity (20%)
  - Theme desirability (15%)
  - Age/Lifecycle stage (15%)
  - Minifigs (10%)
  - Piece count (5%)

- **Interactive Dashboard**: Filter and visualize sets by:
  - Theme (Star Wars, Icons, Ideas, etc.)
  - Retirement status (Retiring, Retired, No)
  - Investment recommendation (Buy, Wait, Skip)
  - Investment score range
  - Popularity (Wanted By count)

- **Data Visualization**: Charts showing average scores by theme and recommendation distribution

- **CSV Export**: Save scored sets for offline analysis

## Setup

### Prerequisites

- Python 3.8+
- A Brickset API key (free from https://brickset.com/tools/webservices)

### Installation

1. Clone the repository and navigate to the directory
2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set up environment variables:
   - Copy `.env.example` to `.env`
   - Add your Brickset API key to `.env`:
     ```
     BRICKSET_API_KEY=your_key_here
     ```

### Running the Application

**Dashboard (Streamlit):**
```bash
streamlit run app.py
```

The dashboard will open at `http://localhost:8501`

**Command-line Analysis:**
```bash
python main.py
```

Generates a scored CSV and prints top investment recommendations

## Project Structure

```
lego-investment-app/
├── app.py                    # Streamlit dashboard
├── main.py                   # CLI analysis script
├── requirements.txt          # Python dependencies
├── .env.example             # Environment variable template
├── .gitignore               # Git ignore rules
├── data/
│   ├── brickset_client.py  # API client for fetching LEGO sets
│   ├── sets.csv            # Raw set data (generated)
│   └── scored_sets.csv     # Sets with investment scores (generated)
└── scoring/
    └── scoring_model.py    # Investment scoring algorithm
```

## Scoring Algorithm

Sets are scored 0-100 based on:

| Factor | Weight | Rationale |
|--------|--------|-----------|
| **Retirement Status** | 35% | Sets retiring soon (Yes) = 90pts; Retired = 55pts; Current = 40pts |
| **Demand (Wanted By)** | 20% | Higher count = better investment potential |
| **Theme** | 15% | Star Wars/Icons score highest (90/85); City scores lowest (40) |
| **Age** | 15% | 2-4 year old sets in "sweet spot" (85pts) for retirement |
| **Minifigs** | 10% | More minifigs = higher collector appeal |
| **Pieces** | 5% | Larger sets may hold value better |

**Recommendations:**
- **Buy**: Score ≥ 75
- **Wait**: Score 60-74
- **Skip**: Score < 60

## API Considerations

- The Brickset API returns sets from 2020 onwards by default (configurable)
- Categories are filtered to "Normal" sets only
- Rate limiting may apply; requests have a 30-second timeout
- API failures log errors but don't crash the application

## Security Notes

- Never commit `.env` files with API keys
- The `.env.example` file documents required variables without sensitive data
- API key validation occurs on startup for the Streamlit app

## Troubleshooting

**Error: BRICKSET_API_KEY environment variable is not set**
- Ensure `.env` file exists in the project root with your API key

**Streamlit shows "No data available"**
- Check internet connection
- Verify API key is valid at https://brickset.com/tools/webservices
- Check application logs for detailed error messages

**Slow dashboard performance**
- First load may take 1-2 minutes to fetch all sets
- Streamlit caches data for 1 hour (TTL=3600)
- Clear cache with Streamlit menu: ⚙️ → Clear Cache

## Future Enhancements

- [ ] Add price tracking from multiple retailers
- [ ] Include historical appreciation data
- [ ] Machine learning model for score refinement
- [ ] User watchlist/portfolio tracking
- [ ] Email alerts for promising sets
- [ ] Dark mode theme
