import os
import sys
import tempfile

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# File DB (not :memory:) so the TestClient's worker thread sees the same database.
_db = os.path.join(tempfile.mkdtemp(prefix="cart3r-test-"), "test.db")
os.environ["DATABASE_URL"] = f"sqlite:///{_db}"
os.environ["SESSION_SECRET"] = "test-secret-key"
os.environ["ADMIN_PASSWORD"] = "testpass"
os.environ["BOT_API_SECRET"] = "bot-secret"
os.environ["STRIPE_SECRET_KEY"] = ""
os.environ["TELEGRAM_BOT_USERNAME"] = "cart3r_test_bot"
os.environ["PLANS_JSON"] = (
    '[{"key":"supporter","name":"Supporter","description":"Test","price_label":"$5/month",'
    '"stripe_price_id":"price_test","discord_role_id":"1","features":["Role"]},'
    '{"key":"vip","name":"VIP","price_label":"$15/month","stripe_price_id":"price_vip",'
    '"trial_days":7,"featured":true,"telegram_chat_id":"-100123"}]'
)
os.environ["PAYMENT_URL"] = "https://throne.com/creator-test"
os.environ["PACKS_JSON"] = (
    '[{"key":"pack1","name":"Pack One","price":"15","preview":"/static/icons/icon-512.png"},'
    '{"key":"broken","name":"No price"}]'
)
