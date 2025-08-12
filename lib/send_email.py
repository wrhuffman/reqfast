import requests
from config import SENDLAYER_KEY


def send_email(recipient, sender, subject, html_content, plain_content=None):
    url = "https://console.sendlayer.com/api/v1/email"

    headers = {
        "Authorization": f"Bearer {SENDLAYER_KEY}",
        "Content-Type": "application/json",
    }

    if plain_content is None:
        plain_content = "Please view this email in HTML format."

    payload = {
        "From": {"email": sender},
        "To": [{"email": recipient}],
        "Subject": subject,
        "ContentType": "HTML",
        "HTMLContent": html_content,
        "PlainContent": plain_content,
    }

    try:
        response = requests.post(url, json=payload, headers=headers)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error sending email: {e}")
        return None


def send_alert_email(recipient, symbol, title, description, sentiment, story_age):
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px;">
        <div style="background-color: #f8f8f8; border: 1px solid #e1e1e1; border-radius: 5px; padding: 20px; margin-bottom: 20px;">
            <div style="background-color: #000; color: white; padding: 15px; border-radius: 5px; margin-bottom: 20px;">
                <h1 style="margin: 0; font-size: 24px;">${symbol}</h1>
            </div>
            
            <div style="margin-bottom: 15px;">
                <strong style="display: inline-block; width: 100px;">Sentiment:</strong>
                <span style="background-color: {{'#4CAF50' if sentiment == 'bullish' else '#f44336' if sentiment == 'bearish' else '#9e9e9e'}}; 
                           color: white; 
                           padding: 5px 10px; 
                           border-radius: 3px;">{sentiment.upper()}</span>
            </div>

            <div style="margin-bottom: 15px;">
                <strong style="display: inline-block; width: 100px;">Alert Age:</strong>
                <span>{story_age} hours ago</span>
            </div>

            <div style="margin-bottom: 15px;">
                <strong style="display: inline-block; width: 100px;">Title:</strong>
                <span>{title}</span>
            </div>

            <div style="margin-bottom: 15px;">
                <strong style="display: inline-block; width: 100px;">Details:</strong>
                <span>{description}</span>
            </div>
        </div>

        <div style="text-align: center; color: #666; font-size: 12px;">
            This is an automated alert from NotPricedInYet. Please conduct your own research before making any investment decisions.
        </div>
    </body>
    </html>
    """

    return send_email(
        recipient=recipient,
        sender="alerts+noreply@notpricedinyet.com",
        subject=f"Trading Alert: {symbol} - {sentiment.upper()}",
        html_content=html_content,
    )


# ... existing code ...

# Update the test call
if __name__ == "__main__":
    send_alert_email(
        "notpricedinyet@gmail.com",
        "AAPL",
        "Apple Announces Revolutionary New Product",
        "Apple Inc. has unveiled a groundbreaking new product that analysts predict will significantly impact the company's revenue stream.",
        "bullish",
        2,  # story age in hours
    )
