try:
    from app import app
    print("Flask app initialized successfully.")

    with app.test_client() as client:
        # We can't test actual DB routes without a running MySQL,
        # but we can check if routes are defined.
        routes = [str(p) for p in app.url_map.iter_rules()]
        print(f"Total routes found: {len(routes)}")

        # Check for some key routes
        expected_routes = ['/', '/about', '/admin/login', '/contact', '/admission']
        for route in expected_routes:
            if any(route in r for r in routes):
                print(f"Confirmed route: {route}")
            else:
                print(f"Missing route: {route}")

except Exception as e:
    print(f"Error during initialization: {e}")
