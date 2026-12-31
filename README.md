# Pakistan E-Commerce Dashboard
## Run
    pip install -r requirements.txt
    streamlit run app.py
## Dataset
Pakistan's Largest E-Commerce Dataset, Zeeshan-ul-hassan Usmani
https://www.kaggle.com/datasets/zusmani/pakistans-largest-ecommerce-dataset
License: Data files © Original Authors
The CSV is kept zipped under data/ with its original name.
## Cleaning
Removed empty rows and unused columns, replaced `\N`, parsed dates, grouped order statuses, clipped negative discounts.
`grand_total` repeats the order total across item rows, so revenue is computed per item.
## Main insights (July 2016 to August 2018, unfiltered)
- 584,524 item records; 54.0% completed, 34.4% cancelled, 11.6% refunded.
- Completed revenue is about PKR 1,241 million.
- Mobiles & Tablets gives 45.8% of completed revenue, then Appliances (16.9%) and Entertainment (14.9%).
- Cash on delivery is the most used payment method (46.5% of items).
