# Mudita Meraki Sales Dashboard

Explore candle sales by date, channel, product and fragrance. All transactions in the included sample are fictional.

## Explore the dashboard

- Start with all filters clear. Vanilla leads the sample with **$340 in net sales** and **16 units**.
- Choose **Online** under **Channel**. The sales total changes to **$335**. Switch **Top fragrances** to **Units** to see Sandalwood lead with 7 units online.
- Select more than one product or fragrance to compare them. A blank filter includes every option. Both dates in the range count. **Reset** restores the full dataset.
- Hover over a point or bar for details. The line connects dates with recorded sales. The bar chart highlights the highest total, including ties, and shows the top ten fragrances for larger files.
- Scroll down to see the exact rows behind the charts.

## How the numbers work

| Metric | Calculation for the selected rows |
| --- | --- |
| Net sales | Multiply quantity by unit price, subtract the row discount once, then add up the results. |
| Orders | Count each order ID once. The sample has 25 item rows across 14 orders. |
| Units sold | Add the quantities. |
| Avg. order value | Divide net sales by the number of matching orders. When a filter hides part of an order, only the visible items contribute. |
| Discounts | Add the discount amounts. |

The full sample has $1,095.00 in net sales, 52 units, an average order value of $78.21 and $45.00 in discounts. Amounts are in US dollars.

## Open the app on Windows

1. In VS Code, open the **Week 1 Project** folder containing `app.py`.
2. Choose **Terminal > New Terminal** and use PowerShell.
3. If the preview is already running, open [the local dashboard](http://127.0.0.1:8501). Otherwise run the command below.

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address=127.0.0.1
```

This uses the project's copy of Python, so you can run it even if Windows cannot find the plain `python` command. Keep the terminal open. If your browser does not open automatically, click the address Streamlit prints in the terminal. To stop a server you started, press **Ctrl+C** in that terminal.

## Try the sample and uploads

1. Look for **Fictional sample data** and **25 rows · 8 columns**. Scroll inside the table to see later records. The first line of the CSV contains the column names and does not count as a sales record.
2. Select **Upload CSV** and choose a file. To try a one-row upload, copy both lines below into a new VS Code file and save it as `practice.csv`. This example is fictional.

```csv
date,order_id,product,fragrance,channel,quantity,unit_price,discount_amount
2026-11-01,TEST001,10 oz Candle,Lavender,Online,1,35.00,0.00
```

3. Click outside the upload panel to see the table. Check that it shows **1 row** and **TEST001**.
4. To test an error, rename `channel` to `source` in the practice file, save it and upload it again. The app should identify the missing and unexpected names. To test an empty file, keep just the original header line.
5. Open **Upload CSV** and select the **X** beside the file to return to the original sample. Uploads do not overwrite the sample file.

Use comma-separated UTF-8 files with exactly the eight names above. Their order can change. Use dates like `2026-11-01`, positive whole quantities and nonnegative dollar amounts with up to two decimal places. Enter `0` for no discount. A discount cannot exceed the value of the items on its row. Fill in all eight fields. The app ignores completely blank rows and displays values as text to preserve details such as leading zeros.

## What each file does

| File | Purpose |
| --- | --- |
| `app.py` | Uses pandas to read and summarize sales, Altair to draw the graphs and Streamlit to display the interactive page. |
| `mudita_meraki_sample_sales.csv` | Supplies the fictional records shown when the app opens. |
| `requirements.txt` | Lists the Streamlit, pandas and Altair versions tested with this project. |
| `.streamlit/config.toml` | Sets the page colors, heading style and Streamlit toolbar options. |
| `README.md` | Contains these instructions. |

The `.venv` folder holds Python and the installed packages for this project.

## Set up a new copy only if needed

The existing project already has a working `.venv`. For a new copy, install Python 3.14 and run these commands from the project folder in PowerShell. The first creates the environment and the second installs the packages.

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

If `py` is unavailable on the original computer, use this command for the first step instead.

```powershell
& "$env:LOCALAPPDATA\Python\bin\python.exe" -m venv .venv
```

Then follow **Open the app on Windows** above.
