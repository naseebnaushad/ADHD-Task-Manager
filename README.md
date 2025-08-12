# ADHD Task Manager

A comprehensive task management application designed specifically for people with ADHD, featuring session-based task tracking, time management, and focus tools.

## 🎯 Features

### Core ADHD Features
- **Session-based Task Management**: Organize tasks into focused work sessions
- **Stopwatch & Timer Integration**: Default stopwatch for open-ended tasks, timer option for deadline-driven work
- **Automatic Task Progression**: Complete a task and automatically move to the next
- **Time Tracking**: Detailed tracking of time spent on each task
- **Focus Mode**: Distraction-free full-screen interface
- **Dashboard Analytics**: Session completion statistics and time analysis

### ADHD-Specific Tools
- **Pomodoro Integration**: Built-in break reminders to prevent burnout
- **Hyperfocus Mode**: Override Pomodoro breaks when in deep focus
- **Visual Progress Indicators**: Clear progress tracking with beautiful UI
- **Session Pause/Resume**: Life-friendly session management
- **Export Functionality**: Export session data to CSV for analysis

## 🚀 Quick Start

### Live Demo
The app is currently deployed and ready to use at:
```
https://adhd-toolkit-2.preview.emergentagent.com
```

### Local Development

#### Prerequisites
- Node.js (v16 or higher)
- Python 3.8+
- MongoDB (local or cloud)

#### Backend Setup
1. Clone the repository
2. Navigate to the backend directory:
```bash
cd backend
```

3. Install Python dependencies:
```bash
pip install -r requirements.txt
```

4. Create a `.env` file:
```bash
MONGO_URL="mongodb://localhost:27017"
DB_NAME="adhd_task_manager"
CORS_ORIGINS="http://localhost:3000"
```

5. Start the backend server:
```bash
uvicorn server:app --host 0.0.0.0 --port 8001 --reload
```

#### Frontend Setup
1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
yarn install
```

3. Create a `.env` file:
```bash
REACT_APP_BACKEND_URL=http://localhost:8001
```

4. Start the development server:
```bash
yarn start
```

The app will be available at `http://localhost:3000`

## 📱 How to Use

### 1. Create a Session
- Click "New Session" on the home page
- Name your session (e.g., "Morning Focus", "Project Sprint")
- Configure Pomodoro settings if desired

### 2. Add Tasks
- Inside a session, click "Add Task"
- Choose between:
  - **Stopwatch**: For open-ended tasks
  - **Timer**: For tasks with specific time limits
- Add task description for context

### 3. Start Working
- Click "Start" on your first task
- Use the timer/stopwatch to track time
- Enable Focus Mode for distraction-free work
- Pause/resume sessions as needed

### 4. Complete Tasks
- Click "Complete" when finished
- Time is automatically recorded
- Next task becomes active automatically

### 5. Review Progress
- View the Dashboard after completing all tasks
- See time spent, completion statistics
- Export data to CSV for further analysis

## 🏗️ Architecture

### Tech Stack
- **Frontend**: React 19, Tailwind CSS
- **Backend**: FastAPI (Python)
- **Database**: MongoDB
- **State Management**: React Hooks
- **API**: RESTful APIs with real-time updates

### Project Structure
```
/
├── backend/
│   ├── server.py          # FastAPI application
│   ├── requirements.txt   # Python dependencies
│   └── .env              # Environment variables
├── frontend/
│   ├── src/
│   │   ├── App.js        # Main React component
│   │   ├── App.css       # Styling
│   │   ├── index.js      # Entry point
│   │   └── index.css     # Global styles
│   ├── package.json      # Node.js dependencies
│   ├── tailwind.config.js
│   └── .env             # Environment variables
└── README.md            # This file
```

## 🎨 Design Philosophy

### ADHD-First Design
- **Soft Pastel Theme**: Calming colors to reduce overstimulation
- **Purple Primary**: #8b5cf6 with gradients for visual appeal
- **Clear Visual Hierarchy**: Easy to scan and understand
- **Minimal Distractions**: Clean, focused interface
- **Responsive Design**: Works on all devices

### Key UI Elements
- **Session Cards**: Hover effects with status indicators
- **Timer Display**: Large, clear time visualization
- **Progress Indicators**: Visual feedback on completion
- **Focus Mode**: Full-screen distraction elimination
- **Gradient Cards**: Beautiful statistics display

## 📊 API Endpoints

### Sessions
- `POST /api/sessions` - Create new session
- `GET /api/sessions` - List all sessions
- `GET /api/sessions/{id}` - Get session details
- `PATCH /api/sessions/{id}` - Update session
- `DELETE /api/sessions/{id}` - Delete session

### Tasks
- `POST /api/sessions/{id}/tasks` - Add task to session
- `GET /api/sessions/{id}/tasks` - Get session tasks
- `PATCH /api/tasks/{id}` - Update task
- `DELETE /api/tasks/{id}` - Delete task

### Time Tracking
- `POST /api/time-entries` - Start time tracking
- `PATCH /api/time-entries/{id}` - End time tracking
- `GET /api/sessions/{id}/time-entries` - Get session time data

### Analytics
- `GET /api/sessions/{id}/dashboard` - Session statistics
- `GET /api/sessions/{id}/export` - Export session data

## 🔧 Configuration

### Environment Variables

#### Backend (.env)
```bash
MONGO_URL="mongodb://localhost:27017"
DB_NAME="adhd_task_manager"
CORS_ORIGINS="http://localhost:3000"
```

#### Frontend (.env)
```bash
REACT_APP_BACKEND_URL=http://localhost:8001
```

### Customization Options
- **Pomodoro Timings**: Adjustable work/break durations
- **Theme Colors**: Customizable via CSS variables
- **Session Settings**: Flexible session configuration
- **Export Formats**: CSV with extensible format options

## 🧪 Testing

### Backend Testing
```bash
cd backend
python -m pytest
```

### Frontend Testing
```bash
cd frontend
yarn test
```

### Manual Testing Checklist
- [ ] Session creation and management
- [ ] Task CRUD operations
- [ ] Timer/stopwatch functionality
- [ ] Focus mode operation
- [ ] Pomodoro settings
- [ ] Export functionality
- [ ] Responsive design
- [ ] Cross-browser compatibility

## 🚀 Deployment

### Production Environment Variables

#### Backend
```bash
MONGO_URL="mongodb+srv://username:password@cluster/database"
DB_NAME="adhd_task_manager_prod"
CORS_ORIGINS="https://yourdomain.com"
```

#### Frontend
```bash
REACT_APP_BACKEND_URL=https://api.yourdomain.com
```

### Build Commands
```bash
# Backend
pip install -r requirements.txt
uvicorn server:app --host 0.0.0.0 --port 8001

# Frontend
yarn install
yarn build
```

## 📈 Future Enhancements

### Planned Features
- [ ] User authentication and profiles
- [ ] Task templates and categories
- [ ] Calendar integration
- [ ] Mobile app version
- [ ] Collaboration features
- [ ] Advanced analytics
- [ ] Notification system
- [ ] Integration with productivity tools

### ADHD-Specific Additions
- [ ] Medication reminders
- [ ] Mood tracking integration
- [ ] Distraction logging
- [ ] Energy level tracking
- [ ] Reward system
- [ ] Social accountability features

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## 📄 License

MIT License - feel free to use this project for personal or commercial purposes.

## 💡 Tips for ADHD Users

### Maximizing Effectiveness
1. **Start Small**: Begin with 2-3 tasks per session
2. **Use Timers**: Even for open-ended tasks, set rough time goals
3. **Take Breaks**: Honor the Pomodoro breaks unless in hyperfocus
4. **Review Data**: Use export feature to identify patterns
5. **Focus Mode**: Use when easily distracted
6. **Session Names**: Use descriptive names for better organization

### Best Practices
- **Morning Sessions**: Plan your day in focused morning sessions
- **Energy Matching**: Match task difficulty to your energy levels
- **Buffer Time**: Add extra time estimates for tasks
- **Celebration**: Acknowledge completions in the dashboard
- **Consistency**: Use regularly to build productive habits

## 🆘 Support

For issues, questions, or feature requests:
1. Check the documentation above
2. Review the codebase for implementation details
3. Test in the live demo environment
4. Create detailed issue reports with steps to reproduce

---

**Built with ❤️ for the ADHD community**

This application is designed by understanding the unique challenges and strengths of ADHD minds. Every feature is intentionally crafted to support focus, reduce overwhelm, and celebrate productivity wins.
