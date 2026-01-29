# Salon & Spa - API Quick Reference

## 🔌 Appointment Management Endpoints

### 1. Complete Appointment
**Mark an appointment as completed (Staff only)**

```http
POST /bookings/appointments/{id}/complete/
Content-Type: application/json
X-CSRFToken: {token}
```

**Authorization:** Staff member assigned to the appointment

**Success Response (200):**
```json
{
  "success": true,
  "message": "Appointment marked as completed",
  "appointment_id": 123,
  "status": "completed"
}
```

**Error Response (403):**
```json
{
  "error": "Permission denied"
}
```

**Error Response (404):**
```json
{
  "detail": "Not found"
}
```

---

### 2. Confirm Appointment
**Confirm a pending appointment (Admin only)**

```http
POST /bookings/appointments/{id}/confirm/
Content-Type: application/json
X-CSRFToken: {token}
```

**Authorization:** Admin users only

**Success Response (200):**
```json
{
  "success": true,
  "message": "Appointment confirmed",
  "appointment_id": 123,
  "status": "confirmed"
}
```

**Error Response (403):**
```json
{
  "error": "Permission denied. Admin access required."
}
```

---

### 3. Cancel Appointment
**Cancel an appointment (Admin or Customer owner)**

```http
POST /bookings/appointments/{id}/cancel/
Content-Type: application/json
X-CSRFToken: {token}
```

**Authorization:** Admin or appointment customer

**Success Response (200):**
```json
{
  "success": true,
  "message": "Appointment cancelled successfully",
  "appointment_id": 123,
  "status": "cancelled"
}
```

**Error Response (403):**
```json
{
  "error": "Permission denied"
}
```

---

### 4. Get Available Time Slots
**Fetch available appointment times for a staff member on a specific date**

```http
GET /bookings/available-slots/
  ?staff_id={staff_id}
  &date={YYYY-MM-DD}
  &service_id={service_id}
```

**Authorization:** Authenticated users

**Query Parameters:**
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| staff_id | integer | Yes | ID of the staff member |
| date | string | Yes | Date in YYYY-MM-DD format |
| service_id | integer | Yes | ID of the service |

**Success Response (200):**
```json
{
  "success": true,
  "available_slots": [
    "09:00",
    "09:30",
    "10:00",
    "10:30",
    "11:00",
    "14:00",
    "14:30",
    "15:00"
  ],
  "date": "2026-01-29",
  "staff": "Sarah Johnson",
  "service": "Deep Tissue Massage"
}
```

**Error Response (400):**
```json
{
  "error": "Missing required parameters"
}
```

**Error Response (400) - Invalid Data:**
```json
{
  "error": "Staff matching query does not exist"
}
```

---

## 🔐 Authentication

All endpoints require authentication via Django session cookies.

**Login:**
```http
POST /auth/login/
Content-Type: application/x-www-form-urlencoded

username={username}&password={password}
```

**CSRF Token:**
All POST requests must include the CSRF token in headers:
```javascript
X-CSRFToken: {csrftoken}
```

Get CSRF token from cookie:
```javascript
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}
const csrftoken = getCookie('csrftoken');
```

---

## 🎯 Example Usage

### JavaScript Fetch Example

```javascript
// Complete an appointment
async function completeAppointment(appointmentId) {
    const csrftoken = getCookie('csrftoken');
    
    try {
        const response = await fetch(`/bookings/appointments/${appointmentId}/complete/`, {
            method: 'POST',
            headers: {
                'X-CSRFToken': csrftoken,
                'Content-Type': 'application/json'
            }
        });
        
        const data = await response.json();
        
        if (data.success) {
            console.log('Appointment completed!');
            // Update UI
        } else {
            console.error('Error:', data.error);
        }
    } catch (error) {
        console.error('Network error:', error);
    }
}

// Load available time slots
async function loadTimeSlots(staffId, date, serviceId) {
    const csrftoken = getCookie('csrftoken');
    
    try {
        const response = await fetch(
            `/bookings/available-slots/?staff_id=${staffId}&date=${date}&service_id=${serviceId}`,
            {
                headers: {
                    'X-CSRFToken': csrftoken
                }
            }
        );
        
        const data = await response.json();
        
        if (data.success) {
            console.log('Available slots:', data.available_slots);
            // Populate time dropdown
        }
    } catch (error) {
        console.error('Error loading slots:', error);
    }
}
```

---

## 🧮 Time Slot Algorithm

### Business Logic

**Business Hours:**
- Start: 9:00 AM
- End: 6:00 PM

**Slot Increment:** 30 minutes

**Availability Check:**
1. Generate all 30-minute slots from 9:00 AM to 6:00 PM
2. For each slot, check if service duration fits before 6:00 PM
3. Check for overlap with existing appointments
4. Only return slots with no conflicts

**Overlap Detection:**
```
Slot overlaps if:
  slot_start < existing_end AND slot_end > existing_start
```

**Example:**
- Service: 60-minute massage
- Staff: Sarah Johnson
- Date: 2026-01-29
- Existing appointment: 10:00 AM - 11:30 AM (90 minutes)

**Result:**
- ✅ 9:00 AM - Available (ends at 10:00 AM, before existing)
- ❌ 9:30 AM - Blocked (overlaps: 9:30-10:30 conflicts with 10:00-11:30)
- ❌ 10:00 AM - Blocked (exact match with existing start)
- ❌ 10:30 AM - Blocked (overlaps)
- ❌ 11:00 AM - Blocked (overlaps)
- ✅ 11:30 AM - Available (starts when existing ends)
- ✅ 12:00 PM - Available
- ... and so on

---

## 📊 Status Codes

| Status | Appointment State |
|--------|------------------|
| `pending` | Awaiting confirmation |
| `confirmed` | Approved and scheduled |
| `completed` | Finished by staff |
| `cancelled` | Cancelled by user/admin |

---

## 🛡️ Permission Matrix

| Action | Customer | Staff | Admin |
|--------|----------|-------|-------|
| Complete Appointment | ❌ | ✅ (own) | ❌ |
| Confirm Appointment | ❌ | ❌ | ✅ |
| Cancel Appointment | ✅ (own) | ❌ | ✅ (any) |
| View Available Slots | ✅ | ✅ | ✅ |

---

## 🔍 Error Handling

### Common Error Patterns

**Missing Parameters (400):**
```json
{
  "error": "Missing required parameters"
}
```

**Permission Denied (403):**
```json
{
  "error": "Permission denied"
}
```

**Not Found (404):**
```json
{
  "detail": "Not found"
}
```

**Invalid Data (400):**
```json
{
  "error": "Staff matching query does not exist"
}
```

### Frontend Error Handling

```javascript
try {
    const response = await fetch(url, options);
    const data = await response.json();
    
    if (response.ok && data.success) {
        // Success
        showToast(data.message, 'success');
    } else {
        // API error
        showToast(data.error || 'An error occurred', 'error');
    }
} catch (error) {
    // Network error
    console.error('Error:', error);
    showToast('Network error. Please try again.', 'error');
}
```

---

## 📝 Notes

- All endpoints use JSON for responses
- POST endpoints require CSRF token
- GET endpoints work with query parameters
- Permission checks happen server-side
- Database changes are atomic (transaction-safe)
- Timestamps are in server timezone (Django settings)

---

## 🚀 Testing with cURL

```bash
# Get available slots
curl "http://127.0.0.1:8000/bookings/available-slots/?staff_id=1&date=2026-01-29&service_id=1" \
  -H "Cookie: sessionid=YOUR_SESSION_ID; csrftoken=YOUR_CSRF_TOKEN"

# Complete appointment
curl -X POST "http://127.0.0.1:8000/bookings/appointments/1/complete/" \
  -H "Cookie: sessionid=YOUR_SESSION_ID; csrftoken=YOUR_CSRF_TOKEN" \
  -H "X-CSRFToken: YOUR_CSRF_TOKEN" \
  -H "Content-Type: application/json"

# Confirm appointment
curl -X POST "http://127.0.0.1:8000/bookings/appointments/1/confirm/" \
  -H "Cookie: sessionid=YOUR_SESSION_ID; csrftoken=YOUR_CSRF_TOKEN" \
  -H "X-CSRFToken: YOUR_CSRF_TOKEN" \
  -H "Content-Type: application/json"
```

Replace `YOUR_SESSION_ID` and `YOUR_CSRF_TOKEN` with actual values from browser cookies.
