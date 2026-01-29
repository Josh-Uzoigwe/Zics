# Quick Start Guide - Salon & Spa System

## 🚀 Getting Started

### 1. Start the Server
```bash
cd C:\Users\USER\Zics
python manage.py runserver
```

Navigate to: **http://127.0.0.1:8000**

---

## 👥 Test Accounts

| Role | Username | Password | Dashboard |
|------|----------|----------|-----------|
| **Admin** | `admin` | `admin123` | Full control - confirm/cancel appointments |
| **Staff** | `staff1` | `password123` | Mark appointments as completed |
| **Customer** | `john` | `password123` | Book appointments, view bookings |

---

## ✨ Key Features to Test

### 1️⃣ Customer: Book an Appointment
1. Login as `john` / `password123`
2. Click **"Book Appointment"**
3. Select a service (e.g., "Deep Tissue Massage")
4. Select staff member (e.g., "Sarah Johnson")
5. Pick a future date
6. **Watch time slots load dynamically!** ⚡
7. Select an available time
8. Add optional notes
9. Click **"Confirm Booking"**

**What's Cool:**
- Time slots show only **available** times
- Prevents double-booking automatically
- Real-time booking summary updates

---

### 2️⃣ Staff: Complete Appointments
1. Login as `staff1` / `password123`
2. View **Today's Schedule**
3. Find a **confirmed** appointment
4. Click **"✓ Mark as Completed"**
5. **Watch the magic:**
   - Button changes to "Processing..."
   - Status badge turns blue "Completed"
   - Toast notification appears!
   - All without page refresh! 🎉

---

### 3️⃣ Admin: Manage Bookings
1. Login as `admin` / `admin123`
2. Scroll to **Recent Appointments** table
3. Find **pending** appointments → Click **"✓ Confirm"**
4. Find **confirmed** appointments → Click **"✕ Cancel"**
5. Confirmation dialog appears before canceling
6. **Watch real-time updates:**
   - Status badge changes color
   - Action buttons update
   - Toast notifications confirm actions

---

## 🧪 Running Tests

### Run All Tests
```bash
python manage.py test bookings.tests -v 2
```

### Test Coverage
- ✅ 22 comprehensive tests
- ✅ API endpoint functionality
- ✅ Permission checks
- ✅ Double-booking prevention
- ✅ Time slot availability
- ✅ Role-based access control

---

## 📁 Project Structure

```
C:\Users\USER\Zics\
├── bookings/
│   ├── views.py          # 4 new API endpoints
│   ├── urls.py           # API routing
│   └── tests.py          # 22 automated tests
├── templates/
│   ├── staff/
│   │   └── dashboard.html    # Complete appointment feature
│   ├── admin/
│   │   └── dashboard.html    # Confirm/cancel features
│   └── customer/
│       └── book.html         # Dynamic time slots
└── API_REFERENCE.md      # Complete API docs
```

---

## 🔌 API Endpoints

### Complete Appointment (Staff)
```http
POST /bookings/appointments/{id}/complete/
```

### Confirm Appointment (Admin)
```http
POST /bookings/appointments/{id}/confirm/
```

### Cancel Appointment (Admin/Customer)
```http
POST /bookings/appointments/{id}/cancel/
```

### Get Available Slots
```http
GET /bookings/available-slots/?staff_id=X&date=YYYY-MM-DD&service_id=Y
```

---

## 🎯 What Makes This Special

### Real-Time Updates
- **No page refresh needed** for any action
- AJAX-powered interactions
- Instant visual feedback

### Smart Scheduling
- Prevents double-booking automatically
- Shows only truly available times
- Accounts for service duration
- Respects business hours (9 AM - 6 PM)

### Professional UX
- Toast notifications for all actions
- Loading states during requests
- Confirmation dialogs for destructive actions
- Color-coded status badges

### Security
- Role-based permissions
- CSRF token protection
- Server-side validation
- Permission checks on all endpoints

---

## 💡 Pro Tips

### Create Test Appointments
1. Login as customer
2. Book multiple appointments at different times
3. Logout and login as staff to see them appear
4. Practice marking them complete

### Test Double-Booking Prevention
1. Book appointment at 10:00 AM (60-min service)
2. Try booking another at 10:30 AM with same staff
3. Notice 10:00 and 10:30 are **not available** ✓

### Explore Admin Features
1. Login as admin
2. Navigate to `/admin/` for Django admin panel
3. Create new services, staff members, or customers
4. Watch them appear in the booking system

---

## 🐛 Troubleshooting

### Time Slots Not Loading?
- Check browser console (F12) for errors
- Verify service, staff, and date are all selected
- Make sure you're logged in

### Permission Denied?
- Verify you're logged in with correct role
- Staff can only complete their own appointments
- Only admins can confirm/cancel appointments

### Server Not Running?
```bash
python manage.py runserver
```

---

## 📚 Documentation

- **[Testing Guide](file:///C:/Users/USER/.gemini/antigravity/brain/b6c251c2-5253-4f98-9aba-ab03e648cec9/testing_guide.md)** - Detailed testing instructions
- **[API Reference](file:///C:/Users/USER/Zics/API_REFERENCE.md)** - Complete API documentation
- **[Feature Summary](file:///C:/Users/USER/.gemini/antigravity/brain/b6c251c2-5253-4f98-9aba-ab03e648cec9/feature_summary.md)** - All features overview
- **[Walkthrough](file:///C:/Users/USER/.gemini/antigravity/brain/b6c251c2-5253-4f98-9aba-ab03e648cec9/walkthrough.md)** - Complete project documentation

---

## 🎉 You're All Set!

The system is fully functional with:
- ✅ Professional UI/UX
- ✅ Real-time AJAX interactions
- ✅ Smart scheduling logic
- ✅ Role-based permissions
- ✅ Comprehensive tests
- ✅ Complete documentation

**Happy testing! 🚀**
