"""Seed the database with shops, sub-shops, demo users, and menu items.

Run after initializing the DB:
    python seed.py
"""

from app import create_app
from models import db, User, Shop, SubShop, MenuItem


def seed():
    app = create_app()
    with app.app_context():
        db.drop_all()
        db.create_all()

        # --- Demo users ---
        users = [
            ("super@example.com", "password", "Super Admin", "superuser"),
            ("rb@example.com", "password", "RB Manager", "rb_admin"),
            ("hw@example.com", "password", "HW Manager", "hw_admin"),
            ("alice@example.com", "password", "Alice Customer", "customer"),
        ]
        for email, pw, name, role in users:
            u = User(email=email, name=name, role=role, phone="+263 77 000 0000")
            u.set_password(pw)
            db.session.add(u)

        # --- Shops ---
        rb = Shop(
            code="RB",
            name="Roasted Bean",
            description=(
                "A cozy in-town cafe with intimate tables, freshly roasted coffee, "
                "and seasonal lunch menus. Pickup or delivery across Bulawayo Town."
            ),
            location="Bulawayo CBD",
            max_party_size=6,
        )
        hw = Shop(
            code="HW",
            name="Hillside Walk",
            description=(
                "A destination dining experience in Hillside featuring outdoor seating, "
                "a poolside event area, and curated boutique shops within."
            ),
            location="Hillside, Bulawayo",
            max_party_size=40,
        )
        db.session.add_all([rb, hw])
        db.session.flush()

        # --- HW sub-shops ---
        sushi = SubShop(
            shop_id=hw.id,
            code="sushi",
            name="Kazu Sushi Bar",
            tagline="Hand-rolled. Hillside-fresh.",
            description="Omakase-style sushi bar tucked inside Hillside Walk.",
            theme="sushi",
        )
        beauty = SubShop(
            shop_id=hw.id,
            code="beauty",
            name="Petal & Polish",
            tagline="Beauty rituals, reimagined.",
            description="Nail studio and beauty parlor offering gel manicures, lashes, and skincare.",
            theme="beauty",
        )
        bakery = SubShop(
            shop_id=hw.id,
            code="bakery",
            name="Sugar Hill Bakery",
            tagline="Sweet things made by hand.",
            description="Custom cakes, fresh-baked pastries, and patisserie classics.",
            theme="bakery",
        )
        db.session.add_all([sushi, beauty, bakery])
        db.session.flush()

        # --- Image helpers (Unsplash) ---
        # Stable Unsplash URLs (using their CDN with fixed photo IDs).
        IMG = {
            # RB
            "espresso": "https://images.unsplash.com/photo-1510707577719-ae7c14805e3a?w=800&auto=format&fit=crop",
            "latte": "https://images.unsplash.com/photo-1541167760496-1628856ab772?w=800&auto=format&fit=crop",
            "cappuccino": "https://images.unsplash.com/photo-1572442388796-11668a67e53d?w=800&auto=format&fit=crop",
            "cold_brew": "https://images.unsplash.com/photo-1461023058943-07fcbe16d735?w=800&auto=format&fit=crop",
            "croissant": "https://images.unsplash.com/photo-1555507036-ab1f4038808a?w=800&auto=format&fit=crop",
            "panini": "https://images.unsplash.com/photo-1509722747041-616f39b57569?w=800&auto=format&fit=crop",
            "salad": "https://images.unsplash.com/photo-1512621776951-a57141f2eefd?w=800&auto=format&fit=crop",
            "soup": "https://images.unsplash.com/photo-1547592180-85f173990554?w=800&auto=format&fit=crop",
            "pasta": "https://images.unsplash.com/photo-1473093295043-cdd812d0e601?w=800&auto=format&fit=crop",
            "cheesecake": "https://images.unsplash.com/photo-1565958011703-44f9829ba187?w=800&auto=format&fit=crop",
            # Sushi
            "nigiri": "https://images.unsplash.com/photo-1579871494447-9811cf80d66c?w=800&auto=format&fit=crop",
            "maki": "https://images.unsplash.com/photo-1553621042-f6e147245754?w=800&auto=format&fit=crop",
            "sashimi": "https://images.unsplash.com/photo-1617196034796-73dfa7b1fd56?w=800&auto=format&fit=crop",
            "ramen": "https://images.unsplash.com/photo-1569718212165-3a8278d5f624?w=800&auto=format&fit=crop",
            "tempura": "https://images.unsplash.com/photo-1606270842972-4ae8d7f9a5f4?w=800&auto=format&fit=crop",
            "miso": "https://images.unsplash.com/photo-1607301406259-dfb186e15de8?w=800&auto=format&fit=crop",
            # Beauty
            "manicure": "https://images.unsplash.com/photo-1604654894610-df63bc536371?w=800&auto=format&fit=crop",
            "pedicure": "https://images.unsplash.com/photo-1610992015732-2449b76344bc?w=800&auto=format&fit=crop",
            "facial": "https://images.unsplash.com/photo-1570172619644-dfd03ed5d881?w=800&auto=format&fit=crop",
            "lashes": "https://images.unsplash.com/photo-1583241800698-9c2e4f9f4f4d?w=800&auto=format&fit=crop",
            "massage": "https://images.unsplash.com/photo-1544161515-4ab6ce6db874?w=800&auto=format&fit=crop",
            "waxing": "https://images.unsplash.com/photo-1522337360788-8b13dee7a37e?w=800&auto=format&fit=crop",
            # Bakery
            "vanilla_cake": "https://images.unsplash.com/photo-1578985545062-69928b1d9587?w=800&auto=format&fit=crop",
            "choc_cake": "https://images.unsplash.com/photo-1602351447937-745cb720612f?w=800&auto=format&fit=crop",
            "cupcakes": "https://images.unsplash.com/photo-1426869981800-95ebf51ce900?w=800&auto=format&fit=crop",
            "macarons": "https://images.unsplash.com/photo-1558326567-98ae2405596b?w=800&auto=format&fit=crop",
            "donuts": "https://images.unsplash.com/photo-1551024601-bec78aea704b?w=800&auto=format&fit=crop",
            "tart": "https://images.unsplash.com/photo-1488477181946-6428a0291777?w=800&auto=format&fit=crop",
        }

        # --- RB menu ---
        rb_items = [
            ("Espresso", "Single origin, double shot", 2.50, "Coffee", IMG["espresso"]),
            ("Cafe Latte", "Steamed milk, velvet finish", 3.50, "Coffee", IMG["latte"]),
            ("Cappuccino", "Classic foam, dusted cocoa", 3.50, "Coffee", IMG["cappuccino"]),
            ("Cold Brew", "Slow-steeped 18 hours", 4.00, "Coffee", IMG["cold_brew"]),
            ("Almond Croissant", "Flaky, warm, almond cream", 3.25, "Pastry", IMG["croissant"]),
            ("Grilled Panini", "Pesto chicken, mozzarella, sundried tomato", 7.50, "Lunch", IMG["panini"]),
            ("Garden Salad", "Mixed leaves, feta, balsamic", 6.50, "Lunch", IMG["salad"]),
            ("Pumpkin Soup", "Roasted pumpkin, cream, sourdough", 5.50, "Lunch", IMG["soup"]),
            ("Pesto Pasta", "Penne, basil pesto, parmesan", 8.50, "Lunch", IMG["pasta"]),
            ("Vanilla Cheesecake", "House-made, berry compote", 4.50, "Dessert", IMG["cheesecake"]),
        ]
        for name, desc, price, cat, img in rb_items:
            db.session.add(MenuItem(
                shop_id=rb.id, name=name, description=desc, price=price,
                category=cat, image_url=img,
            ))

        # --- HW main restaurant items ---
        hw_main_items = [
            ("Hillside Burger", "Wagyu patty, smoked cheddar, brioche", 12.00, "Mains", IMG["panini"]),
            ("Truffle Pasta", "Fettuccine, black truffle, parmesan", 14.50, "Mains", IMG["pasta"]),
            ("Poolside Cobb", "Avo, bacon, blue cheese, egg", 11.00, "Salads", IMG["salad"]),
            ("Roast Pumpkin Bisque", "Cream, toasted seeds", 6.50, "Starters", IMG["soup"]),
            ("House Espresso", "Locally roasted blend", 3.00, "Coffee", IMG["espresso"]),
        ]
        for name, desc, price, cat, img in hw_main_items:
            db.session.add(MenuItem(
                shop_id=hw.id, name=name, description=desc, price=price,
                category=cat, image_url=img,
            ))

        # --- Sushi sub-shop ---
        sushi_items = [
            ("Salmon Nigiri", "Two pieces, fresh wasabi", 6.50, "Nigiri", IMG["nigiri"]),
            ("Tuna Sashimi", "Six slices, soy ponzu", 9.00, "Sashimi", IMG["sashimi"]),
            ("Dragon Roll", "Eel, avocado, unagi glaze", 12.50, "Maki", IMG["maki"]),
            ("Spicy Tuna Roll", "Eight pieces, sriracha mayo", 10.00, "Maki", IMG["maki"]),
            ("Tonkotsu Ramen", "Pork bone broth, chashu, egg", 13.00, "Ramen", IMG["ramen"]),
            ("Vegetable Tempura", "Light batter, dipping sauce", 7.50, "Sides", IMG["tempura"]),
            ("Miso Soup", "Tofu, wakame, scallions", 3.50, "Sides", IMG["miso"]),
        ]
        for name, desc, price, cat, img in sushi_items:
            db.session.add(MenuItem(
                shop_id=hw.id, sub_shop_id=sushi.id, name=name, description=desc,
                price=price, category=cat, image_url=img,
            ))

        # --- Beauty sub-shop ---
        beauty_items = [
            ("Classic Manicure", "Shape, cuticle, polish", 18.00, "Nails", IMG["manicure"]),
            ("Gel Pedicure", "Long-lasting gel finish", 28.00, "Nails", IMG["pedicure"]),
            ("Express Facial", "Cleanse, exfoliate, hydrate", 35.00, "Skincare", IMG["facial"]),
            ("Lash Extensions", "Classic full set", 45.00, "Lashes & Brows", IMG["lashes"]),
            ("Relaxation Massage", "60 minute Swedish", 50.00, "Spa", IMG["massage"]),
            ("Brow Wax & Tint", "Shape and define", 22.00, "Lashes & Brows", IMG["waxing"]),
        ]
        for name, desc, price, cat, img in beauty_items:
            db.session.add(MenuItem(
                shop_id=hw.id, sub_shop_id=beauty.id, name=name, description=desc,
                price=price, category=cat, image_url=img,
            ))

        # --- Bakery sub-shop ---
        bakery_items = [
            ("Vanilla Bean Cake", "Whole 8\" cake, buttercream", 35.00, "Whole Cakes", IMG["vanilla_cake"]),
            ("Chocolate Truffle Cake", "Dark chocolate ganache", 40.00, "Whole Cakes", IMG["choc_cake"]),
            ("Cupcake Box (6)", "Mixed flavors", 18.00, "Cupcakes", IMG["cupcakes"]),
            ("French Macarons (12)", "Six classic flavors", 24.00, "Patisserie", IMG["macarons"]),
            ("Glazed Donuts (6)", "Hand-glazed daily", 12.00, "Donuts", IMG["donuts"]),
            ("Lemon Tart", "Buttery shortcrust, citrus curd", 6.50, "Patisserie", IMG["tart"]),
        ]
        for name, desc, price, cat, img in bakery_items:
            db.session.add(MenuItem(
                shop_id=hw.id, sub_shop_id=bakery.id, name=name, description=desc,
                price=price, category=cat, image_url=img,
            ))

        db.session.commit()
        print("Database seeded successfully.")
        print("\nDemo accounts (password is 'password' for all):")
        print("  super@example.com    (superuser)")
        print("  rb@example.com       (Roasted Bean admin)")
        print("  hw@example.com       (Hillside Walk admin)")
        print("  alice@example.com    (customer)")


if __name__ == "__main__":
    seed()
