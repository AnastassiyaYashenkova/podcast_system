import json  #for working with json file
import psycopg2  #for working with PostgreSQL
import re  #for extracting data fron the text

with open('products_200.json', 'r', encoding = 'utf-8') as file:
    product_200 = json.load(file)  #uploads json file

conn = psycopg2.connect(
    dbname='products_Yashenkova_Anastassiya',
    user='postgres',
    password='2309',
    host='localhost',
    port='5432'
)
cur = conn.cursor()  #connects to the database 

cur.execute('DROP TABLE IF EXISTS products')

cur.execute('''
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY,
        brand TEXT,
        model TEXT,
        price_value DECIMAL(10,2),
        currency CHAR(3),
        country_origin TEXT,
        color TEXT,
        weight_g INTEGER,
        product_code TEXT UNIQUE
        );
''')  #creates table with required columns

def extract_brand_and_model(description):
    match = re.search(r'^(.*?)\s+model\s+([A-Za-z0-9\-]+)', description)
    if match:
        brand = match.group(1).strip()
        model = match.group(2).strip()
        return brand, model
    return None, None  #searches for words relative to their position from the word "model" and returns them as brand and model

def extract_price_value_and_currency(description):
    match = re.search(r'Price:\s+([0-9.]+|None)\s*([A-Za-z]{3})?', description)
    if match:
        price_value = match.group(1) if match.group(1) != "None" else None
        currency = match.group(2) if match.group(2) != "None" else None
        return price_value, currency
    return None, None  #searches for number and word relative to their position from the word "Price" and returns them as price_value and currency

def extract_country_origin(description):
    match = re.search(r'Origin:\s+([^\.]+)', description)
    if match:
        return match.group(1).strip()
    return None #searches for word relative to its position from the word "Origin" and returns it as a country_origin

def extract_color(description):
    match = re.search(r'Color:\s+([^\.]+)', description)
    if match:
        color = match.group(1).strip()
        return None if color == "Not specified" else color
    return None  #searches for word relative to its position from the word "Color" and returns it as a color
    
def extract_weight_g(description):
    match = re.search(r'Weight:\s+(\d+)\s+g', description)
    if match:
        return match.group(1).strip()
    return None  #searches for number relative to its position from the word "Weight" and returns it as a weight_g

def extract_product_code(description):
    match = re.search(r'Code:\s+(\d+)', description)
    if match:
        return match.group(1).strip()
    return None #searches for number relative to its position from the word "Code" and returns it as a product_code

for item in product_200:
    description = item['description']

    brand, model = extract_brand_and_model(description)
    price_value, currency = extract_price_value_and_currency(description)
    country_origin = extract_country_origin(description)
    color = extract_color(description)
    weight_g = extract_weight_g(description)
    product_code = extract_product_code(description)
                      
    cur.execute('''
        INSERT INTO products (id, brand, model, price_value, currency, country_origin, color, weight_g, product_code)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (id) DO UPDATE
        SET brand = EXCLUDED.brand,
        model = EXCLUDED.model,
        price_value = EXCLUDED.price_value,
        currency = EXCLUDED.currency,
        country_origin = EXCLUDED.country_origin,
        color = EXCLUDED.color,
        weight_g = EXCLUDED.weight_g,
        product_code = EXCLUDED.product_code;
    ''', (
        item['id'],
        brand,
        model,
        price_value,
        currency,
        country_origin,
        color,
        weight_g,
        product_code
    ))  #inserts rows with data into the database
             

conn.commit()
cur.close()
conn.close()  #closes connection with the database
        
