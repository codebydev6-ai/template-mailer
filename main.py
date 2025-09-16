from fastapi import FastAPI, BackgroundTasks, Form, Query
from fastapi.responses import JSONResponse
from fastapi.templating import Jinja2Templates
from pydantic import EmailStr
from email.mime.text import MIMEText
import aiosmtplib
import config

app = FastAPI()
templates = Jinja2Templates(directory="templates")

async def send_email_background(name: str, email: str):
    # Render HTML template
    template = templates.get_template("template.html")
    html_content = template.render(name=name, email=email)

    # Create email message
    message = MIMEText(html_content, "html")
    message["From"] = config.EMAIL_USER
    message["To"] = email
    message["Subject"] = "Welcome Email"

    # Send email
    await aiosmtplib.send(
        message,
        hostname=config.EMAIL_HOST,
        port=config.EMAIL_PORT,
        start_tls=True,
        username=config.EMAIL_USER,
        password=config.EMAIL_PASSWORD
    )

@app.get("/")
async def root():
    return {"message": "FastAPI Email API is running"}

@app.post("/send-email")
async def send_email(background_tasks: BackgroundTasks, name: str = Form(...), email: EmailStr = Form(...)):
    background_tasks.add_task(send_email_background, name, email)
    return JSONResponse({"message": "Email send on your email account"})


@app.get("/send-email")
async def send_email(name: str = Query(...), email: EmailStr = Query(...)):
    success = await send_email(name, email)
    if success:
        return JSONResponse({"message": f"✅ Email sent successfully to {email}"})
    else:
        return JSONResponse({"error": f"❌ Failed to send email to {email}"}, status_code=500)