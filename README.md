# SupplyMind AI 🤖

An AI-powered supply chain management platform that leverages machine learning for demand forecasting, risk assessment, and intelligent automation.

## 🚀 Features

### **AI/ML Capabilities**
- **🔮 Demand Forecasting**: Random Forest-based 30-day demand prediction with confidence intervals
- **⚠️ Risk Assessment**: Multi-dimensional risk scoring for suppliers and inventory
- **🤖 AI Copilot**: Conversational AI assistant for supply chain insights
- **📊 Anomaly Detection**: Identify unusual patterns in supply chain data

### **Core Functionality**
- **📦 Inventory Management**: Real-time stock monitoring and alerts
- **📋 Order Tracking**: Complete order lifecycle management
- **👥 Supplier Management**: Performance evaluation and relationship tracking
- **📈 Analytics Dashboard**: Comprehensive KPI monitoring

## 🛠️ Tech Stack

### **Backend**
- **Framework**: Django 4.2.7 with Django REST Framework
- **Database**: MongoDB (planned) / SQLite (current)
- **AI/ML**: Scikit-learn, Pandas, NumPy
- **Authentication**: JWT tokens
- **API Documentation**: drf-spectacular

### **Frontend**
- **Framework**: Next.js 14 with TypeScript
- **Styling**: Tailwind CSS
- **UI Components**: Lucide React icons
- **State Management**: React hooks
- **Charts**: Custom SVG components

### **AI Services**
- **Forecasting**: Random Forest regression with feature engineering
- **Risk Analysis**: Multi-factor risk scoring algorithms
- **NLP**: Context-aware conversational AI

## 📁 Project Structure

```
supplymind-ai-v2/
├── backend/                    # Django backend
│   ├── api/                   # API endpoints
│   ├── ai_services/           # AI/ML modules
│   │   ├── forecasting.py     # Demand forecasting
│   │   ├── risk_scoring.py    # Risk assessment
│   │   └── ai_copilot.py      # AI assistant
│   └── requirements.txt       # Python dependencies
├── frontend/                  # Next.js frontend
│   ├── src/
│   │   ├── pages/            # Next.js pages
│   │   ├── components/       # React components
│   │   └── lib/             # API client
│   └── package.json          # Node.js dependencies
└── README.md                 # This file
```

## 🚀 Quick Start

### **Prerequisites**
- Python 3.8+
- Node.js 18+
- MongoDB (for production) / SQLite (for development)
- npm or yarn

### **Backend Setup**

#### **Option 1: Development (SQLite)**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 8000
```

#### **Option 2: Production (MongoDB)**
```bash
# Install MongoDB first (see MongoDB Setup section)
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
pip install djongo  # MongoDB connector for Django
python manage.py migrate
python manage.py runserver 8000
```

### **Frontend Setup**
```bash
cd frontend
npm install
npm run dev
```

### **Access the Application**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/api/

## 🗄️ Database Setup

### **MongoDB Setup (Production)**

#### **Option 1: MongoDB Atlas (Cloud)**
1. Create account at [MongoDB Atlas](https://www.mongodb.com/cloud/atlas)
2. Create a free cluster
3. Get your connection string
4. Add connection string to environment variables

#### **Option 2: Local MongoDB**
```bash
# Windows
# Download and install MongoDB from https://www.mongodb.com/try/download/community

# macOS
brew install mongodb-community
brew services start mongodb-community

# Linux
sudo apt-get install mongodb
sudo systemctl start mongodb
```

#### **Configure Django for MongoDB**
1. Install `djongo`:
```bash
pip install djongo
```

2. Update `backend/api/settings.py`:
```python
DATABASES = {
    'default': {
        'ENGINE': 'djongo',
        'NAME': 'supplymind_ai',
        'CLIENT': {
            'host': 'mongodb://localhost:27017/supplymind_ai',
        }
    }
}
```

### **Environment Variables**
Create a `.env` file in the backend directory:
```bash
# Database
DB_NAME=supplymind_ai
DB_HOST=localhost
DB_PORT=27017
DB_USERNAME=your_username
DB_PASSWORD=your_password

# Django
SECRET_KEY=your-secret-key
DEBUG=False
ALLOWED_HOSTS=localhost,127.0.0.1,yourdomain.com

# CORS
CORS_ALLOWED_ORIGINS=http://localhost:3000,https://yourdomain.com
```

## 📊 API Endpoints

### **Core Endpoints**
- `GET /api/health/` - Health check
- `GET /api/info/` - API information
- `GET /api/dashboard/` - Dashboard data

### **AI/ML Endpoints**
- `GET /api/forecasts/` - Demand forecasting
- `GET /api/risks/` - Risk assessment
- `POST /api/copilot/` - AI assistant chat

## 🤖 AI Features

### **Demand Forecasting**
- Historical data analysis
- Seasonal pattern detection
- 30-day predictions with confidence intervals
- Feature importance analysis

### **Risk Assessment**
- Supplier risk scoring (delivery, quality, financial, geographic)
- Inventory risk analysis (stockout, obsolescence, holding costs)
- Supply chain disruption prediction
- Risk scenario modeling

### **AI Copilot**
- Context-aware supply chain advice
- Knowledge base integration
- Conversation history
- Multi-language support

## 📈 Dashboard Features

- **Real-time KPIs**: Inventory levels, orders, suppliers, risk scores
- **AI Insights**: Live forecasting and risk assessment
- **Interactive Charts**: Trend visualization
- **Alert System**: Critical notifications
- **Quick Actions**: Common operations

## 🧪 Testing

```bash
# Backend tests
cd backend
python manage.py test

# Frontend tests
cd frontend
npm test
```

## 🤝 Collaboration Guide

### **For Friends Who Want to Contribute**

#### **1. Fork and Clone**
```bash
# Fork the repository on GitHub
git clone https://github.com/YOUR_USERNAME/supplymind-ai.git
cd supplymind-ai
```

#### **2. Setup Development Environment**
```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Frontend
cd ../frontend
npm install
```

#### **3. Create Feature Branch**
```bash
git checkout -b feature/your-feature-name
```

#### **4. Make Changes**
- Backend: Add new features in `backend/`
- Frontend: Add new features in `frontend/src/`
- AI: Add new models in `backend/ai_services/`

#### **5. Test Your Changes**
```bash
# Backend tests
cd backend
python manage.py test

# Frontend tests
cd frontend
npm test
```

#### **6. Commit and Push**
```bash
git add .
git commit -m "Add your feature description"
git push origin feature/your-feature-name
```

#### **7. Create Pull Request**
- Go to GitHub
- Click "New Pull Request"
- Describe your changes
- Submit for review

## 🔧 Development Workflow

### **Code Style**
- **Python**: Follow PEP 8
- **TypeScript**: Use ESLint and Prettier
- **Commits**: Use conventional commit messages

### **Branch Naming**
- `feature/feature-name` - New features
- `bugfix/bug-description` - Bug fixes
- `hotfix/urgent-fix` - Critical fixes
- `docs/documentation-update` - Documentation

### **Commit Messages**
```
feat: Add demand forecasting API
fix: Resolve dashboard loading issue
docs: Update installation guide
test: Add unit tests for risk scoring
```

## 📦 Deployment

### **Backend Deployment**
```bash
# Collect static files
python manage.py collectstatic

# Production settings
DEBUG=False
ALLOWED_HOSTS=['yourdomain.com']
```

### **Frontend Deployment**
```bash
# Build for production
npm run build

# Start production server
npm start
```

### **Docker Deployment**
```bash
# Build and run containers
docker-compose up -d
```

## 🐛 Known Issues & Fixes Needed

### **High Priority**
1. **MongoDB Integration**: Currently using SQLite, need to migrate to MongoDB
   - **Fix**: Install `djongo` and update database settings
   - **Files to modify**: `backend/api/settings.py`, `backend/requirements.txt`

2. **Authentication System**: Basic JWT setup, need full auth flow
   - **Fix**: Implement user registration, login, and session management
   - **Files to modify**: `backend/api/views.py`, `frontend/src/pages/`

3. **Real-time Updates**: Dashboard doesn't update in real-time
   - **Fix**: Implement WebSocket connections
   - **Files to modify**: `backend/api/consumers.py`, `frontend/src/hooks/`

### **Medium Priority**
4. **Error Handling**: Limited error handling in AI services
   - **Fix**: Add comprehensive try-catch blocks and user-friendly error messages
   - **Files to modify**: `backend/ai_services/*.py`

5. **Data Validation**: No input validation for API endpoints
   - **Fix**: Add Django serializers and validation
   - **Files to modify**: `backend/api/serializers.py`

6. **Testing Coverage**: Minimal test coverage
   - **Fix**: Add unit tests for all major components
   - **Files to create**: `backend/tests/`, `frontend/src/tests/`

### **Low Priority**
7. **UI/UX Improvements**: Basic styling, needs enhancement
   - **Fix**: Improve responsive design and add animations
   - **Files to modify**: `frontend/src/styles/`, `frontend/src/components/`

8. **Documentation**: API documentation needs improvement
   - **Fix**: Add detailed API docs with examples
   - **Files to modify**: `backend/api/docs/`

## 🎯 Roadmap

- [ ] **MongoDB Integration** - Complete database migration
- [ ] **User Authentication** - Full auth system with roles
- [ ] **Real-time Dashboard** - WebSocket integration
- [ ] **Mobile App** - React Native mobile application
- [ ] **Advanced Analytics** - More sophisticated ML models
- [ ] **Multi-tenant Support** - Support multiple organizations
- [ ] **API Rate Limiting** - Implement rate limiting
- [ ] **Caching System** - Redis integration for performance

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For issues and questions:
- Create an issue on GitHub
- Check the documentation
- Review the API endpoints
- Contact the maintainer: wahab.hammoud@e-polytechnique.ma

## 🙏 Acknowledgments

- **Scikit-learn** for machine learning capabilities
- **Django** for the robust backend framework
- **Next.js** for the modern frontend framework
- **Tailwind CSS** for the utility-first CSS framework

---

**Built with ❤️ by Wahab Hammoud and contributors**

## 📞 Getting Help

If you're a friend trying to contribute:
1. **Read this README** completely
2. **Set up your environment** following the guide
3. **Join our Discord/Slack** (if available)
4. **Ask questions** in GitHub Issues
5. **Start small** with good first issues

Happy coding! 🚀
