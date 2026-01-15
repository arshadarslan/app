# API Contracts - UI/UX Designer Portfolio

## Overview
This document captures the API contracts for the portfolio website backend integration.

## Mock Data Location
`/app/frontend/src/data/mock.js` - Contains all placeholder data for:
- personalInfo (name, email, social links)
- aboutData (bio, milestones)
- projectsData (portfolio projects)
- skillsData (services, tools)
- testimonialsData (client reviews)

## API Endpoints

### 1. Contact Form Submission
**Endpoint:** `POST /api/contact`

**Purpose:** Submit contact form messages and store in database

**Request Body:**
```json
{
  "name": "string (required)",
  "email": "string (required, valid email)",
  "message": "string (required, min 10 chars)"
}
```

**Success Response (201):**
```json
{
  "success": true,
  "message": "Message sent successfully",
  "data": {
    "id": "uuid",
    "name": "John Doe",
    "email": "john@example.com",
    "message": "Project inquiry...",
    "created_at": "2025-07-05T12:00:00Z"
  }
}
```

**Error Response (400):**
```json
{
  "success": false,
  "message": "Validation error",
  "errors": {
    "email": "Invalid email format"
  }
}
```

### 2. Get Contact Submissions (Admin)
**Endpoint:** `GET /api/contact`

**Purpose:** Retrieve all contact form submissions

**Response (200):**
```json
{
  "success": true,
  "data": [
    {
      "id": "uuid",
      "name": "John Doe",
      "email": "john@example.com",
      "message": "Project inquiry...",
      "created_at": "2025-07-05T12:00:00Z",
      "read": false
    }
  ],
  "total": 1
}
```

## Database Models

### ContactSubmission
```python
{
  "id": "UUID (auto-generated)",
  "name": "string",
  "email": "string",
  "message": "string",
  "read": "boolean (default: false)",
  "created_at": "datetime (auto-generated)"
}
```

## Frontend Integration Points

### ContactPage.jsx
**Current:** Mock submission with setTimeout
**Change to:** Real API call to POST /api/contact

```javascript
// Replace mock submission with:
const response = await axios.post(`${API}/contact`, formData);
```

## Environment Variables
- `MONGO_URL` - MongoDB connection string (already configured)
- `DB_NAME` - Database name (already configured)

## Notes
- Projects, testimonials, skills remain as static mock data (no backend needed for MVP)
- Contact form is the only dynamic feature requiring backend
