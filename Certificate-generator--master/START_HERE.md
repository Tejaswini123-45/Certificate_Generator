# 🚀 START HERE - CertFlow AI Quick Access

**Status:** ✅ **SYSTEM IS RUNNING AND READY!**

---

## 🎯 QUICK ACCESS

### **Open the Application**

**Click this link:** [http://localhost:5173](http://localhost:5173)

Or copy and paste into your browser:
```
http://localhost:5173
```

---

## 🔐 LOGIN CREDENTIALS

```
Email:    admin@certflow.ai
Password: Admin123!
```

---

## 📋 QUICK START STEPS

### **1. Open the Application**
- Go to: http://localhost:5173
- You'll see the CertFlow AI landing page

### **2. Login**
- Click "Admin Portal" button
- Enter email: `admin@certflow.ai`
- Enter password: `Admin123!`
- Click "Sign In"

### **3. Create Your First Event**
- Click "New Event" or "Create Event"
- Fill in:
  - Event Name (e.g., "Tech Conference 2026")
  - Description
  - Event Date
  - Location (optional)
- Click "Create"

### **4. Upload Certificate Template**
- Select your event
- Click "Upload Template"
- Choose a PNG or JPEG image
- Template uploaded!

### **5. Add Participants**

**Option A: Single Participant**
- Click "Add Participant"
- Enter name and email
- Click "Add"

**Option B: Bulk Upload**
- Prepare Excel file with columns: `Name`, `Email`
- Click "Upload Excel"
- Select file
- Participants imported!

### **6. Monitor & Manage**
- View participant list
- Check claim status
- Resend emails if needed
- Track certificates

---

## 🌐 IMPORTANT URLS

| Service | URL | Description |
|---------|-----|-------------|
| **Frontend** | http://localhost:5173 | Main application |
| **Admin Login** | http://localhost:5173/admin/login | Direct login page |
| **Backend API** | http://localhost:8000 | API server |
| **API Docs** | http://localhost:8000/docs | Interactive API documentation |
| **Health Check** | http://localhost:8000/health | Server status |

---

## ✅ SYSTEM STATUS

- **Backend:** ✅ Running on port 8000
- **Frontend:** ✅ Running on port 5173
- **Database:** ✅ Mock database active
- **Tests:** ✅ 100% passing (10/10)
- **Authentication:** ✅ Working
- **All Features:** ✅ Operational

---

## 📚 DOCUMENTATION

- **SYSTEM_STATUS.md** - Complete system overview and status
- **ADMIN_CREDENTIALS.md** - Detailed admin guide
- **test_complete_flow.py** - Run comprehensive tests
- **API Docs** - http://localhost:8000/docs

---

## 🧪 TEST THE SYSTEM

Run comprehensive tests:
```bash
python test_complete_flow.py
```

Expected result: **10/10 tests passing (100%)**

---

## 🛑 STOP THE SERVERS

If you need to stop the servers:

**Backend:**
- Go to the terminal running the backend
- Press `Ctrl+C`

**Frontend:**
- Go to the terminal running the frontend
- Press `Ctrl+C`

---

## 🔄 RESTART THE SERVERS

If servers are stopped, restart them:

**Backend:**
```bash
cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Frontend:**
```bash
cd frontend
npm run dev
```

---

## 🆘 TROUBLESHOOTING

### **Can't Access Frontend?**
1. Check if frontend is running (should see "Local: http://localhost:5173")
2. Try: http://127.0.0.1:5173
3. Check browser console (F12) for errors

### **Login Not Working?**
1. Verify credentials: `admin@certflow.ai` / `Admin123!`
2. Check backend is running
3. Check browser console for errors
4. Try clearing browser cache

### **Backend Errors?**
1. Check backend terminal for error messages
2. Verify all dependencies installed
3. Check .env file exists
4. Try restarting backend

---

## 🎉 YOU'RE ALL SET!

The system is fully operational and ready to use. Just open http://localhost:5173 and start creating events!

**Need help?** Check SYSTEM_STATUS.md for detailed documentation.

---

**Last Updated:** April 22, 2026  
**System Status:** ✅ FULLY OPERATIONAL  
**Test Success Rate:** 100%

---

*CertFlow AI - Generate. Verify. Deliver.* 🎉
