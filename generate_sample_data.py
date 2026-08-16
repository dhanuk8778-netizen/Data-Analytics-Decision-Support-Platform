"""Generate a realistic sample CSV for the Customer Intelligence Dashboard."""
import csv
import random
import os
from datetime import datetime, timedelta

random.seed(42)

CUSTOMERS = [
    ("Aarav Sharma", "9876543210"),
    ("Priya Patel", "9876543211"),
    ("Rohan Gupta", "9876543212"),
    ("Sneha Reddy", "9876543213"),
    ("Vikram Singh", "9876543214"),
    ("Ananya Iyer", "9876543215"),
    ("Rahul Verma", "9876543216"),
    ("Divya Nair", "9876543217"),
    ("Amit Kumar", "9876543218"),
    ("Kavya Joshi", "9876543219"),
    ("Arjun Menon", "9876543220"),
    ("Meera Das", "9876543221"),
    ("Siddharth Rao", "9876543222"),
    ("Neha Agarwal", "9876543223"),
    ("Karan Malhotra", "9876543224"),
    ("Pooja Bhat", "9876543225"),
    ("Nikhil Desai", "9876543226"),
    ("Ritu Saxena", "9876543227"),
    ("Varun Tiwari", "9876543228"),
    ("Shruti Kapoor", "9876543229"),
    ("Manish Pandey", "9876543230"),
    ("Aisha Begum", "9876543231"),
    ("Deepak Choudhary", "9876543232"),
    ("Tanvi Mishra", "9876543233"),
    ("Rajesh Pillai", "9876543234"),
    ("Swati Kulkarni", "9876543235"),
    ("Abhishek Jain", "9876543236"),
    ("Nandini Hegde", "9876543237"),
    ("Prakash Shetty", "9876543238"),
    ("Aditi Banerjee", "9876543239"),
]

CHANNELS = ["Dine-in", "Zomato", "Swiggy", "Direct Online"]
CHANNEL_WEIGHTS = [0.34, 0.26, 0.23, 0.17]

CATEGORIES = {
    "Starters": [
        ("Paneer Tikka", 220), ("Chicken Tikka", 280), ("Veg Spring Rolls", 180),
        ("Fish Amritsari", 320), ("Hara Bhara Kebab", 190), ("Tandoori Mushroom", 210),
    ],
    "Main Course": [
        ("Butter Chicken", 350), ("Dal Makhani", 250), ("Paneer Butter Masala", 280),
        ("Biryani Chicken", 320), ("Biryani Veg", 260), ("Rogan Josh", 380),
        ("Chole Bhature", 200), ("Palak Paneer", 260), ("Fish Curry", 340),
    ],
    "Desserts": [
        ("Gulab Jamun", 120), ("Rasmalai", 140), ("Kulfi", 100),
        ("Gajar Ka Halwa", 130), ("Jalebi", 90), ("Brownie Sundae", 180),
    ],
    "Beverages": [
        ("Mango Lassi", 110), ("Masala Chai", 60), ("Cold Coffee", 130),
        ("Fresh Lime Soda", 80), ("Buttermilk", 50), ("Mocktail", 150),
    ],
    "Breads": [
        ("Butter Naan", 60), ("Garlic Naan", 70), ("Tandoori Roti", 40),
        ("Laccha Paratha", 80), ("Missi Roti", 50),
    ],
}

PAYMENT_METHODS = ["Cash", "UPI", "Credit Card", "Debit Card", "Wallet"]
PAYMENT_WEIGHTS = [0.15, 0.45, 0.20, 0.12, 0.08]

START_DATE = datetime(2025, 1, 1)
END_DATE = datetime(2025, 6, 30)
TOTAL_ORDERS = 3740


def generate():
    rows = []
    order_id = 10001
    current_date = START_DATE
    days = (END_DATE - START_DATE).days + 1
    orders_per_day_base = TOTAL_ORDERS / days

    for day_offset in range(days):
        current_date = START_DATE + timedelta(days=day_offset)
        # Weekends get more orders
        is_weekend = current_date.weekday() >= 5
        daily_orders = int(orders_per_day_base * (random.uniform(1.1, 1.4) if is_weekend else random.uniform(0.7, 1.1)))

        for _ in range(daily_orders):
            customer = random.choice(CUSTOMERS)
            channel = random.choices(CHANNELS, weights=CHANNEL_WEIGHTS, k=1)[0]
            payment = random.choices(PAYMENT_METHODS, weights=PAYMENT_WEIGHTS, k=1)[0]

            # Pick 1-4 items per order
            num_items = random.choices([1, 2, 3, 4], weights=[0.2, 0.4, 0.3, 0.1], k=1)[0]
            cats = random.choices(list(CATEGORIES.keys()), k=num_items)

            for cat in cats:
                item_name, item_price = random.choice(CATEGORIES[cat])
                quantity = random.choices([1, 2, 3], weights=[0.7, 0.25, 0.05], k=1)[0]
                order_value = item_price * quantity
                discount = random.choice([0, 0, 0, 10, 20, 30, 50]) if channel != "Dine-in" else 0
                total_bill = max(order_value - discount, order_value * 0.8)
                food_cost = round(order_value * random.uniform(0.28, 0.38), 2)

                hour = random.randint(11, 22)
                minute = random.randint(0, 59)
                time_str = f"{hour:02d}:{minute:02d}"

                rows.append({
                    "customer_name": customer[0],
                    "customer_phone": customer[1],
                    "date": current_date.strftime("%d-%m-%Y"),
                    "time": time_str,
                    "order_id": f"ORD{order_id}",
                    "order_items": item_name,
                    "order_value": round(order_value, 2),
                    "total_bill": round(total_bill, 2),
                    "order_channel": channel,
                    "category": cat,
                    "food_cost": food_cost,
                    "quantity": quantity,
                    "discount": discount,
                    "payment_method": payment,
                })

            order_id += 1

    # Write CSV
    output_path = os.path.join(os.path.dirname(__file__), "sample_data.csv")
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "customer_name", "customer_phone", "date", "time",
            "order_id", "order_items", "order_value", "total_bill",
            "order_channel", "category", "food_cost", "quantity",
            "discount", "payment_method",
        ])
        writer.writeheader()
        writer.writerows(rows)

    print(f"Generated {len(rows)} rows across {order_id - 10001} orders -> {output_path}")


if __name__ == "__main__":
    generate()
