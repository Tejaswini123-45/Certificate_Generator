# 🔐 CERTFLOW AI - ADMIN CREDENTIALS

## **Admin Account Created Successfully** ✅

**Created:** April 22, 2026  
**Status:** Active and Verified

---

## 👤 **ADMIN LOGIN CREDENTIALS**

### **Email:**
```
admin@certflow.ai
```

### **Password:**
```
Admin123!
```

### **Account Details:**
- **Full Name:** Admin User
- **Organization:** CertFlow AI
- **Account ID:** 69e7cbcd40d136f1ca166dd5
- **Status:** Active
- **Created:** April 21, 2026

---

## 🌐 **LOGIN URLS**

### **Frontend Login:**
```
http://localhost:5174/admin/login
```

### **API Login (Direct):**
```
POST http://localhost:8000/api/auth/login
```

---

## 🚀 **HOW TO LOGIN**

### **Option 1: Web Interface (Recommended)**

1. Open your browser
2. Navigate to: http://localhost:5174
3. Click "Admin Portal" button
4. Enter credentials:
   - Email: `admin@certflow.ai`
   - Password: `Admin123!`
5. Click "Sign In"
6. You'll be redirected to the admin dashboard

### **Option 2: API Direct**

```bash
# Using curl
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin@certflow.ai&password=Admin123!"

# Response will include JWT token
```

### **Option 3: API Documentation**

1. Open: http://localhost:8000/docs
2. Find "POST /api/auth/login"
3. Click "Try it out"
4. Enter credentials
5. Click "Execute"

---

## 🎯 **WHAT YOU CAN DO**

Once logged in, you can:

### **Event Management**
- ✅ Create new events
- ✅ View all events
- ✅ Update event details
- ✅ Delete events
- ✅ Upload certificate templates

### **Participant Management**
- ✅ Add single participants
- ✅ Upload Excel files with bulk participants
- ✅ View participant lists
- ✅ Check claim status
- ✅ Resend verification emails

### **Certificate Management**
- ✅ Upload certificate templates
- ✅ Generate certificates
- ✅ Track certificate claims
- ✅ View statistics

---

## 📊 **ADMIN DASHBOARD FEATURES**

### **Event Sidebar**
- View all your events
- See participant counts
- Quick event selection

### **Event Statistics**
- Total participants
- Claimed certificates
- Pending claims

### **Quick Actions**
- Upload certificate template (PNG/JPEG)
- Upload participant Excel file
- Resend verification emails

### **Participant List**
- View all participants for selected event
- See claim status (pending/claimed)
- Resend emails with one click

---

## 🔒 **SECURITY INFORMATION**

### **Password Requirements**
- Minimum 8 characters
- Contains letters and numbers
- Special characters recommended

### **Session Information**
- JWT token expires in 30 minutes
- Automatic logout on expiry
- Re-login required after expiry

### **Account Security**
- Password hashed with bcrypt (12 rounds)
- Rate limiting: 10 login attempts per minute
- Token-based authentication

---

## 📝 **ADDITIONAL ADMIN ACCOUNTS**

### **To Create More Admins:**

**Option 1: Via Web Interface**
1. Go to http://localhost:5174/admin/login
2. Click "Register" (if available)
3. Fill in details
4. Submit

**Option 2: Via API**
```bash
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "newadmin@example.com",
    "password": "SecurePass123!",
    "full_name": "New Admin",
    "organization": "Your Organization"
  }'
```

**Option 3: Via Test Script**
```bash
python test_api.py
# This creates a test admin automatically
```

---

## 🧪 **TESTING THE ACCOUNT**

### **Quick Test:**
```bash
# Test login
python -c "
import requests
response = requests.post(
    'http://localhost:8000/api/auth/login',
    data={'username': 'admin@certflow.ai', 'password': 'Admin123!'}
)
print('✅ Login successful!' if response.status_code == 200 else '❌ Login failed')
print(f'Token: {response.json()[\"access_token\"][:50]}...')
"
```

---

## 🔄 **PASSWORD RESET**

### **If You Forget Password:**

Currently, password reset is not implemented. To reset:

**Option 1: Create New Account**
- Register with a different email

**Option 2: Database Reset**
- Delete mock_data_admins.json
- Restart backend
- Register again

**Option 3: Manual Update**
- Edit mock_data_admins.json
- Update password hash
- Restart backend

---

## 📞 **TROUBLESHOOTING**

### **Login Failed?**

1. **Check credentials:**
   - Email: `admin@certflow.ai`
   - Password: `Admin123!` (case-sensitive)

2. **Check backend is running:**
   ```bash
   curl http://localhost:8000/health
   ```

3. **Check frontend is running:**
   ```bash
   curl http://localhost:5174
   ```

4. **Check rate limiting:**
   - Wait 1 minute if you've tried too many times

5. **Check browser console:**
   - Open DevTools (F12)
   - Look for error messages

### **Token Expired?**
- JWT tokens expire after 30 minutes
- Simply login again to get a new token

### **Can't Access Dashboard?**
- Make sure you're logged in
- Check if token is valid
- Try logging out and back in

---

## 🎓 **EXAMPLE WORKFLOW**

### **Complete Admin Workflow:**

1. **Login**
   - Go to http://localhost:5174/admin/login
   - Enter: `admin@certflow.ai` / `Admin123!`
   - Click "Sign In"

2. **Create Event**
   - Click "New Event" button
   - Fill in event details:
     - Name: "Tech Conference 2026"
     - Description: "Annual tech conference"
     - Date: Select date
   - Click "Create"

3. **Upload Template**
   - Select the event
   - Click "Upload Template"
   - Choose PNG/JPEG file
   - Template uploaded

4. **Add Participants**
   - Click "Upload Excel"
   - Choose Excel file with columns: Name, Email
   - Participants imported

5. **Monitor Claims**
   - View participant list
   - Check claim status
   - Resend emails if needed

---

## 📊 **ACCOUNT STATISTICS**

### **Current Account:**
- **Email:** admin@certflow.ai
- **Status:** ✅ Active
- **Created:** April 21, 2026
- **Events:** 0 (ready to create)
- **Participants:** 0 (ready to add)

---

## 🚀 **NEXT STEPS**

1. ✅ **Login to Dashboard**
   - http://localhost:5174/admin/login

2. ✅ **Create Your First Event**
   - Click "New Event"
   - Fill in details

3. ✅ **Upload Certificate Template**
   - Select event
   - Upload PNG/JPEG template

4. ✅ **Add Participants**
   - Upload Excel file
   - Or add manually

5. ✅ **Monitor Claims**
   - View participant status
   - Resend emails as needed

---

## 🔐 **SECURITY BEST PRACTICES**

### **For Production:**

1. **Change Default Password**
   - Use strong, unique password
   - Minimum 12 characters
   - Mix of letters, numbers, symbols

2. **Secure Credentials**
   - Don't share credentials
   - Don't commit to version control
   - Use environment variables

3. **Enable 2FA** (Future)
   - Two-factor authentication
   - Additional security layer

4. **Regular Password Updates**
   - Change password every 90 days
   - Use password manager

5. **Monitor Access**
   - Check login logs
   - Review account activity

---

## 📝 **IMPORTANT NOTES**

### **Development Environment:**
- ✅ This is a development account
- ✅ Data stored in mock database (JSON files)
- ✅ Perfect for testing and development

### **Production Environment:**
- ⚠️ Change password before production
- ⚠️ Use MongoDB Atlas for persistence
- ⚠️ Enable HTTPS/SSL
- ⚠️ Set up proper user management

### **Data Persistence:**
- Mock database stores data in: `backend/mock_data_admins.json`
- Data persists between restarts
- Backup this file to preserve accounts

---

## 🎉 **YOU'RE ALL SET!**

Your admin account is ready to use. Login now and start creating events!

**Quick Access:**
- **Dashboard:** http://localhost:5174/admin/login
- **Email:** admin@certflow.ai
- **Password:** Admin123!

---

**Document Created:** April 22, 2026  
**Status:** ✅ Active Account  
**Ready to Use:** YES

---

*CertFlow AI - Generate. Verify. Deliver.* 🎉
