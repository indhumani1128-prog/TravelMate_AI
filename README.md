
# TravelMate AI
## Smart Travel Planning Application

### 1. Project Overview

TravelMate AI is an AI-powered travel planning web application
that helps users explore destinations, search travel packages,
plan trips and book travel packages.

The application integrates an AI chatbot to provide travel
recommendations, package information, general knowledge
and customer support.

### 2. Problem Statement

Traditional travel planning requires users to search multiple
websites to compare destinations, prices, hotels and travel
packages.

TravelMate AI simplifies this process by providing travel
information and booking services in a single platform.

### 3. Project Objectives

- Simplify travel planning.
- Provide Indian and international travel packages.
- Offer AI-powered travel assistance.
- Manage travel bookings.
- Provide role-based access.
- Improve customer support.

### 4. Technologies Used

Frontend:
- HTML
- CSS
- JavaScript
- Jinja2 Templates

Backend:
- Python
- Flask

Database and Data Storage:
- SQLite
- CSV Files

Artificial Intelligence:
- Google Gemini API

Development Tool:
- Visual Studio Code

### 5. Key Features

- User Registration and Login
- Role-Based Authentication
- Indian Travel Packages
- International Travel Packages
- Destination and Budget-Based Search
- Travel Package Booking
- Booking Confirmation
- Booking History
- AI-Powered Chatbot
- Customer Support
- Admin Dashboard
- Travel Agent Dashboard

### 6. User Roles

#### Admin

- View registered users.
- View travel agents.
- View Indian travel packages.
- View international travel packages.
- View all bookings.
- View booking history.

#### User / Traveller

- Register and log in.
- Search travel destinations.
- Explore travel packages.
- Book travel packages.
- Access personal booking history.
- Interact with the AI chatbot.

#### Travel Agent

- Log in to the agent dashboard.
- Add travel packages.
- Manage assigned travel packages.

### 7. System Architecture

User Interface
      |
Flask Backend
      |
Application Logic
      |
SQLite Database / CSV Dataset / Gemini API
      |
Application Response

### 8. Project Workflow

1. User registers or logs in.
2. User searches for a travel destination.
3. Application retrieves matching package details.
4. User selects a suitable package.
5. User enters booking information.
6. Booking information is saved.
7. User receives booking confirmation.
8. Admin can monitor booking records.

### 9. AI Chatbot Workflow

1. User enters a question.
2. JavaScript sends the question to the Flask backend.
3. Flask processes the user request.
4. The application checks customer support information
   and travel package datasets.
5. General questions are processed using Gemini API.
6. The response is returned to the chatbot interface.

### 10. Project Structure

TravelMate_AI/
    app/
        templates/
        static/
            css/
            js/
            images/
    data/
        travel_packages.csv
        international_packages.csv
        bookings.csv
    database.py
    travelmate.db
    run.py
    requirements.txt
    README.md
    .env

### 11. Installation Steps

Step 1: Open the project folder in Visual Studio Code.

Step 2: Create a virtual environment.

    python -m venv venv

Step 3: Activate the virtual environment on Windows.

    .\venv\Scripts\Activate.ps1

Step 4: Install the required libraries.

    pip install -r requirements.txt

Step 5: Create a .env file and configure the Gemini API key.

    GEMINI_API_KEY=your_api_key_here

Never share or publish your actual API key.

Step 6: Run the application.

    python run.py

Step 7: Open the application in a web browser.

    http://127.0.0.1:5000

### 12. Customer Support

The application provides demo customer support information,
including office location, contact details, working hours,
booking assistance and cancellation enquiries.

### 13. Project Limitations

- Internet access is required for Gemini AI responses.
- The application uses a limited travel package dataset.
- Online payment integration is not implemented.
- Live weather information is not currently integrated.
- The application currently runs in a local environment.
- Legacy booking records require ownership verification.

### 14. Future Enhancements

- Live Weather API Integration
- Voice-Enabled AI Chatbot
- Online Payment Gateway
- Machine Learning-Based Recommendations
- Real-Time Flight and Hotel Integration
- Multilingual Support
- Cloud Deployment

### 15. Conclusion

TravelMate AI combines web development, database management
and artificial intelligence to simplify travel planning.

The application provides a centralised platform for travel
package discovery, booking and AI-powered customer assistance.

### 16. Project Domain

Travel and Tourism
Artificial Intelligence
Web Application Development

### 17. Project Type

Educational AI-Powered Full Stack Web Application
