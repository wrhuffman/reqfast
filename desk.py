from supabase import create_client, Client

from config import SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY

# Create a Supabase client
supabase: Client = create_client(SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY)


response = supabase.auth.sign_in_with_password(
    {
        "email": "warren.r.huffman@gmail.com",  # Replace with the user's email
        "password": "Savanzapa!s1701",  # Replace with the password to test
    }
)

if response.get("error"):
    print("Login failed:", response["error"]["message"])
else:
    print("Login successful:", response["user"])
