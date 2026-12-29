# Python Data Analysis: Amazon India Sales

**Krishna Parekh, MCA**

This project uses Python to clean the shop's data, draw charts and test ideas, so we learn what is really going on.

**[Open the interactive guide](https://krishu1234512345-alt.github.io/ecommerce-python-data-analysis/readme.html)** It explains this project with pictures, small games and a quiz.

[![Interactive guide](images/guide.png)](https://krishu1234512345-alt.github.io/ecommerce-python-data-analysis/readme.html)

## Project definition

A detective looks at clues, throws away the bad ones and works out what happened. **Data analysis** is the same. The clues are numbers. The charts help us see the answer.

## Project scope

**It does this**

* Cleans messy data and explains each fix
* Draws 7 charts
* Tests if a difference is real or just luck
* Suggests 5 actions for the shop

**It does not do this**

* Does not guess the future (see the data science project)
* Does not prove why something happens, only that it happens together
* Does not show profit, because the data has no costs

## The dataset, before any analysis

The data is a long list of orders from one Indian clothing shop on Amazon.in: 1,28,975 rows and 24 columns, from 31 March to 29 June 2022. Each row is one product on a bill. Here are four real rows, with codes in place of the real order numbers:

| Order ID | Date | Status | Fulfilment | Category | Size | Qty | Amount | ship-city |
|---|---|---|---|---|---|---|---|---|
| ORD_000001 | 04-30-22 | Cancelled | Merchant | Set | S | 0 | 647.62 | MUMBAI |
| ORD_000002 | 04-30-22 | Shipped - Delivered to Buyer | Merchant | kurta | 3XL | 1 | 406.0 | BENGALURU |
| ORD_000003 | 04-30-22 | Shipped | Amazon | kurta | XL | 1 | 329.0 | NAVI MUMBAI |
| ORD_000008 | 04-30-22 | Shipped - Delivered to Buyer | Merchant | kurta | S | 1 | 399.0 | HYDERABAD |

Read the first row like this: someone in Mumbai ordered a clothing set in size S for ₹647.62. Then the order was cancelled, so the quantity became 0.

**[DATASET.md](DATASET.md)** explains all 24 columns, the 7 original files and the problems in the raw data.

**Data inside this project:** The folder `data/clean` has three files ready to use: **orders** (1,28,975 rows), **stock** (9,169 rows) and **international** (18,635 rows). Names of customers and real order numbers were removed. You do not need to download anything else.

## How it works

1. **Read the data.** Python opens the order file.
2. **Look for problems.** It finds empty prices, strange spellings and two half-finished days.
3. **Draw.** It turns numbers into charts, so our eyes can spot patterns.
4. **Test.** It checks if a difference is big enough to be real.
5. **Explain.** It writes down what the shop should do next.

## Functions and features

| Part | What it is | What it does for you |
|---|---|---|
| `src/clean.py` | Cleans the data | Fixes names, hides private details |
| `src/analysis.py` | Draws charts and runs tests | Saves 7 pictures and a results file |
| `notebooks/sales_analysis.ipynb` | The full story | Shows code, charts and notes together |
| `charts` | The finished pictures | Ready for a report |
| `tests` | Automatic checks | Eight small tests |

## Languages and tools

| Tool | What it is | Think of it as |
|---|---|---|
| **Python** | A programming language that reads almost like English | A recipe the computer follows |
| **pandas** | A Python tool for tables | A super-fast calculator for lists |
| **matplotlib** | A Python tool for drawing charts | A box of coloured pencils |
| **statsmodels and SciPy** | Tools for checking ideas with maths | A fair judge |
| **Jupyter Notebook** | A page that mixes code, charts and words | A science lab diary |

## Use case

* **A shop owner** learns which clothes to make more of.
* **A marketing team** knows which clothes to show in each state.
* **A delivery team** sees that parcels sent by the shop are cancelled more often.

## Run it on your laptop

1. Install [Python](https://www.python.org/downloads/) 3.10 or newer.
2. On the GitHub page press the green **Code** button, then **Download ZIP**. Unzip it.
3. Open a terminal in the folder and type:

```bash
python run.py
```

On a Mac, type `python3 run.py`. The first time takes a few minutes, because it downloads the tools it needs. Your charts appear in the `charts` folder.

## Results

Out of every 100 order lines, about 14 were cancelled. When the shop sent the parcel it was 17 or 18. When Amazon sent it, it was about 13.

![Daily sales](charts/01_daily_trend.png)

## More detail

### What I found

1. **Sales are slowing.** Net sales peaked in early May and drifted down by about INR 2,400 a day (95% range 1,300 to 3,400).
2. **Two products and three states carry the business.** Sets and kurtas are 77% of net sales. Maharashtra, Karnataka and Telangana are 40%.
3. **Seller-shipped orders cancel more.** The odds are 1.45 times higher, even after allowing for category, state, month and size.
4. **Taste differs by region.** Sets are 60% of sales in Uttar Pradesh but 39% in Kerala, where western dresses are far stronger.

| | |
|---|---|
| ![Pareto](charts/05_pareto.png) | ![Cancellation](charts/06_cancellation_by_shipper.png) |
| ![States](charts/03_top_states.png) | ![Mix](charts/07_state_category_mix.png) |

### Recommendations

| Action | Why | Possible value |
|---|---|---|
| Trial Amazon shipping on part of the seller-shipped range | Cancellation gap of 4.7 points | About INR 5.6 lakh in three months if half the gap closes, before shipping cost and fees |
| Restock dress JNE3797 first | Six of its seven sizes have under 3 days of stock | INR 10.4 lakh of its 30-day demand is not covered by stock |
| Clear SKUs with no sale in 91 days | 44,236 units, 18% of stock | Frees cash and space. Cost is not in the data |
| Promote sets in the north, dresses and kurtas in the south | Product mix differs by state | Needs a test to size |
| Record returns for Amazon-shipped orders | They are missing for 70% of lines | Makes the true return rate visible |

### Skills shown

* **Python:** pandas, matplotlib, reusable modules, tests
* **Statistics:** chi-square, Mann-Whitney, logistic regression with controls, time trend with robust errors, effect sizes
* **Judgement:** separating association from cause, spotting partial days, leaving blanks blank

Start with the notebook: [`notebooks/sales_analysis.ipynb`](notebooks/sales_analysis.ipynb)

### Limits

No cost data, no customer ID, and only three months, so there is no profit, loyalty or yearly season analysis here. The shipping result is an association. A trial is needed to prove cause.

## About me

**Krishna Parekh**, Master of Computer Applications (MCA, IGNOU, First Class) and Bachelor of Computer Applications (First Class). Based in Bhavnagar, Gujarat, India. This is an independent portfolio project on public data. It is not connected to Amazon or the seller.

**One dataset, seven projects:** [SQL Analytics](https://github.com/krishu1234512345-alt/ecommerce-sql-analytics) | [Python Data Analysis](https://github.com/krishu1234512345-alt/ecommerce-python-data-analysis) | [Data Science](https://github.com/krishu1234512345-alt/ecommerce-sales-forecasting-ml) | [Excel Dashboard](https://github.com/krishu1234512345-alt/ecommerce-excel-sales-dashboard) | [BI Dashboard](https://github.com/krishu1234512345-alt/ecommerce-streamlit-bi-dashboard) | [Case Study Website](https://github.com/krishu1234512345-alt/ecommerce-case-study-website) | [Android App](https://github.com/krishu1234512345-alt/ecommerce-sales-android-app)
