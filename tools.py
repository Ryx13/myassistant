import logging
import os  # <--- Added
import smtplib  # <--- Added
from email.mime.text import MIMEText  # <--- Added
from email.mime.multipart import MIMEMultipart  # <--- Added
from typing import Optional  # <--- Added

from livekit.agents import function_tool, RunContext
import requests
from langchain_community.tools import DuckDuckGoSearchRun

@function_tool()
async def get_weather(context: RunContext, city: str) -> str:  
    """
    Get the current weather for a given city. 
    Returns a string containing the temperature and condition (e.g., 'London: 15°C').
    Use the returned string to answer the user directly.
    """
    try:
        response = requests.get(f"http://wttr.in/{city}?format=3")
        if response.status_code == 200:
            weather_data = response.text.strip()
            logging.info(f"Weather data: {weather_data}")
            return f"The current weather in {city} is: {weather_data}"
        else:
            logging.error(f"Failed to get weather for {city}: {response.status_code}")
            return f"Could not retrieve weather for {city}."
    except Exception as e:
        logging.error(f"Error while getting weather for {city}: {e}")
        return f"An error occurred while retrieving weather for {city}."

@function_tool()
async def search_web(context: RunContext, query: str) -> str:
    """
    Perform a web search using DuckDuckGo and return the top result.
    """
    try:
        results = DuckDuckGoSearchRun().run(tool_input=query)
        logging.info(f"Search results for '{query}': {results}")
        return results
    except Exception as e:
        logging.error(f"Error while searching the web for '{query}': {e}")
        return f"An error occurred while searching the web for '{query}'."

# FIX: Removed indentation so this is not inside search_web
@function_tool()
async def send_email(
    context: RunContext,
    to_email: str,
    subject: str,
    message: str,
    cc_email: Optional[str] = None) -> str:
    """
    Send an email through Gmail SMTP.

    Args:
        to_email (str): Recipient email address.
        subject (str): Subject of the email.
        message (str): Body of the email.
        cc_email (Optional[str]): CC email address.
    """
    try:
        smtp_server = "smtp.gmail.com"
        smtp_port = 587

        # FIX: Use os.getenv for consistency
        gmail_user = os.getenv("GMAIL_USER")
        gmail_password = os.getenv("GMAIL_APP_PASSWORD")

        if not gmail_user or not gmail_password:
            logging.error("Gmail credentials are not set.")
            return "Email credentials are not configured."
        
        msg = MIMEMultipart()
        msg['From'] = gmail_user
        msg['To'] = to_email
        msg['Subject'] = subject

        recipients = [to_email]
        if cc_email:
            msg['Cc'] = cc_email
            recipients.append(cc_email)

        msg.attach(MIMEText(message, 'plain'))

        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(gmail_user, gmail_password)

        text = msg.as_string()
        server.sendmail(gmail_user, recipients, text) 
        server.quit()

        logging.info(f"Email sent to {to_email} with subject '{subject}'")
        return f"Email successfully sent to {to_email}."
    
    except smtplib.SMTPAuthenticationError:
        logging.error("Failed to authenticate with the SMTP server.")
        return "Authentication failed. Please check your email credentials."
    except smtplib.SMTPException as e:
        logging.error(f"SMTP error occurred: {e}")
        return f"An SMTP error occurred: {e}"
    except Exception as e:
        logging.error(f"Error while sending email: {e}")
        return f"An error occurred while sending the email: {e}"