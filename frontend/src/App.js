import React, { useState, useEffect, useRef } from "react";
import "./App.css";
import axios from "axios";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Timer/Stopwatch Hook
const useTimer = (initialTime = 0, isCountdown = false) => {
  const [time, setTime] = useState(initialTime);
  const [isRunning, setIsRunning] = useState(false);
  const intervalRef = useRef(null);

  useEffect(() => {
    if (isRunning) {
      intervalRef.current = setInterval(() => {
        setTime(prevTime => {
          if (isCountdown) {
            if (prevTime <= 1) {
              setIsRunning(false);
              return 0;
            }
            return prevTime - 1;
          } else {
            return prevTime + 1;
          }
        });
      }, 1000);
    } else {
      clearInterval(intervalRef.current);
    }

    return () => clearInterval(intervalRef.current);
  }, [isRunning, isCountdown]);

  const start = () => setIsRunning(true);
  const pause = () => setIsRunning(false);
  const reset = () => {
    setTime(initialTime);
    setIsRunning(false);
  };

  return { time, isRunning, start, pause, reset, setTime };
};

// Format time helper
const formatTime = (seconds) => {
  const hours = Math.floor(seconds / 3600);
  const minutes = Math.floor((seconds % 3600) / 60);
  const secs = seconds % 60;
  
  if (hours > 0) {
    return `${hours}:${minutes.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  }
  return `${minutes}:${secs.toString().padStart(2, '0')}`;
};

// Components
const SessionCard = ({ session, onSelect, onDelete }) => (
  <div className="session-card" onClick={() => onSelect(session)}>
    <div className="flex justify-between items-start mb-3">
      <h3 className="session-title">{session.name}</h3>
      <div className="flex gap-2">
        <span className={`status-badge ${session.is_active ? 'status-active' : session.is_paused ? 'status-paused' : 'status-inactive'}`}>
          {session.is_active ? 'Active' : session.is_paused ? 'Paused' : 'Inactive'}
        </span>
        <button
          onClick={(e) => {
            e.stopPropagation();
            onDelete(session.id);
          }}
          className="delete-btn"
        >
          <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
          </svg>
        </button>
      </div>
    </div>
    <div className="session-stats">
      <div className="stat-item">
        <span className="stat-value">{session.tasks?.length || 0}</span>
        <span className="stat-label">Tasks</span>
      </div>
      <div className="stat-item">
        <span className="stat-value">{formatTime(session.total_time || 0)}</span>
        <span className="stat-label">Total Time</span>
      </div>
    </div>
  </div>
);

const TaskItem = ({ task, isActive, onStart, onComplete, onEdit, onDelete }) => (
  <div className={`task-item ${isActive ? 'task-active' : ''} ${task.is_completed ? 'task-completed' : ''}`}>
    <div className="flex-1">
      <h4 className="task-title">{task.title}</h4>
      {task.description && <p className="task-description">{task.description}</p>}
      <div className="task-meta">
        <span className="timer-type-badge">{task.timer_type}</span>
        {task.timer_duration && (
          <span className="timer-duration">{formatTime(task.timer_duration)}</span>
        )}
        <span className="time-spent">Time: {formatTime(task.time_spent)}</span>
      </div>
    </div>
    <div className="task-actions">
      {!task.is_completed && (
        <>
          <button onClick={() => onStart(task)} className="btn-primary" disabled={isActive}>
            {isActive ? 'Running' : 'Start'}
          </button>
          <button onClick={() => onComplete(task)} className="btn-success">
            Complete
          </button>
        </>
      )}
      <button onClick={() => onEdit(task)} className="btn-secondary">
        Edit
      </button>
      <button onClick={() => onDelete(task.id)} className="btn-danger">
        Delete
      </button>
    </div>
  </div>
);

const TimerDisplay = ({ time, isRunning, timerType, onStart, onPause, onReset }) => (
  <div className="timer-display">
    <div className="timer-circle">
      <span className="timer-time">{formatTime(time)}</span>
      <span className="timer-label">{timerType === 'timer' ? 'Countdown' : 'Stopwatch'}</span>
    </div>
    <div className="timer-controls">
      <button onClick={isRunning ? onPause : onStart} className="btn-primary">
        {isRunning ? 'Pause' : 'Start'}
      </button>
      <button onClick={onReset} className="btn-secondary">Reset</button>
    </div>
  </div>
);

const PomodoroPanel = ({ session, onTogglePomodoro, onToggleHyperfocus, onUpdateSettings }) => {
  const [workDuration, setWorkDuration] = useState(session.work_duration / 60);
  const [breakDuration, setBreakDuration] = useState(session.break_duration / 60);

  return (
    <div className="pomodoro-panel">
      <h3>Focus Settings</h3>
      <div className="settings-row">
        <label className="toggle-label">
          <input
            type="checkbox"
            checked={session.pomodoro_enabled}
            onChange={onTogglePomodoro}
          />
          <span>Pomodoro Breaks</span>
        </label>
        <label className="toggle-label">
          <input
            type="checkbox"
            checked={session.hyperfocus_mode}
            onChange={onToggleHyperfocus}
          />
          <span>Hyperfocus Mode</span>
        </label>
      </div>
      {session.pomodoro_enabled && !session.hyperfocus_mode && (
        <div className="duration-settings">
          <div className="setting-item">
            <label>Work Duration (min)</label>
            <input
              type="number"
              value={workDuration}
              onChange={(e) => setWorkDuration(Number(e.target.value))}
              onBlur={() => onUpdateSettings({ work_duration: workDuration * 60 })}
              min="1"
              max="120"
            />
          </div>
          <div className="setting-item">
            <label>Break Duration (min)</label>
            <input
              type="number"
              value={breakDuration}
              onChange={(e) => setBreakDuration(Number(e.target.value))}
              onBlur={() => onUpdateSettings({ break_duration: breakDuration * 60 })}
              min="1"
              max="60"
            />
          </div>
        </div>
      )}
    </div>
  );
};

// Main App Component
const App = () => {
  const [sessions, setSessions] = useState([]);
  const [currentSession, setCurrentSession] = useState(null);
  const [tasks, setTasks] = useState([]);
  const [currentTaskIndex, setCurrentTaskIndex] = useState(0);
  const [currentTimeEntry, setCurrentTimeEntry] = useState(null);
  const [view, setView] = useState('sessions'); // 'sessions', 'session', 'dashboard'
  const [showNewSession, setShowNewSession] = useState(false);
  const [showNewTask, setShowNewTask] = useState(false);
  const [focusMode, setFocusMode] = useState(false);

  // New session form
  const [newSessionName, setNewSessionName] = useState('');
  const [newTaskTitle, setNewTaskTitle] = useState('');
  const [newTaskDescription, setNewTaskDescription] = useState('');
  const [newTaskType, setNewTaskType] = useState('stopwatch');
  const [newTaskDuration, setNewTaskDuration] = useState('');

  // Timer
  const currentTask = tasks[currentTaskIndex];
  const initialTime = currentTask?.timer_type === 'timer' ? currentTask.timer_duration : 0;
  const isCountdown = currentTask?.timer_type === 'timer';
  const { time, isRunning, start, pause, reset, setTime } = useTimer(initialTime, isCountdown);

  // Load sessions on mount
  useEffect(() => {
    loadSessions();
  }, []);

  // Pomodoro logic
  useEffect(() => {
    if (currentSession?.pomodoro_enabled && !currentSession?.hyperfocus_mode && isRunning) {
      const workTime = currentSession.work_duration;
      if (time >= workTime && currentTask?.timer_type === 'stopwatch') {
        pause();
        alert(`Take a ${currentSession.break_duration / 60} minute break!`);
      }
    }
  }, [time, currentSession, isRunning, currentTask]);

  const loadSessions = async () => {
    try {
      const response = await axios.get(`${API}/sessions`);
      setSessions(response.data);
    } catch (error) {
      console.error('Error loading sessions:', error);
    }
  };

  const createSession = async () => {
    if (!newSessionName.trim()) return;
    
    try {
      const response = await axios.post(`${API}/sessions`, {
        name: newSessionName
      });
      setSessions([response.data, ...sessions]);
      setNewSessionName('');
      setShowNewSession(false);
    } catch (error) {
      console.error('Error creating session:', error);
    }
  };

  const deleteSession = async (sessionId) => {
    if (!window.confirm('Are you sure you want to delete this session?')) return;
    
    try {
      await axios.delete(`${API}/sessions/${sessionId}`);
      setSessions(sessions.filter(s => s.id !== sessionId));
      if (currentSession?.id === sessionId) {
        setCurrentSession(null);
        setView('sessions');
      }
    } catch (error) {
      console.error('Error deleting session:', error);
    }
  };

  const selectSession = async (session) => {
    setCurrentSession(session);
    await loadSessionTasks(session.id);
    setCurrentTaskIndex(session.current_task_index || 0);
    setView('session');
  };

  const loadSessionTasks = async (sessionId) => {
    try {
      const response = await axios.get(`${API}/sessions/${sessionId}/tasks`);
      setTasks(response.data);
    } catch (error) {
      console.error('Error loading tasks:', error);
    }
  };

  const createTask = async () => {
    if (!newTaskTitle.trim()) return;
    
    try {
      const taskData = {
        title: newTaskTitle,
        description: newTaskDescription,
        timer_type: newTaskType,
        timer_duration: newTaskType === 'timer' ? parseInt(newTaskDuration) * 60 : null
      };
      
      const response = await axios.post(`${API}/sessions/${currentSession.id}/tasks`, taskData);
      setTasks([...tasks, response.data]);
      setNewTaskTitle('');
      setNewTaskDescription('');
      setNewTaskType('stopwatch');
      setNewTaskDuration('');
      setShowNewTask(false);
    } catch (error) {
      console.error('Error creating task:', error);
    }
  };

  const startTask = async (task) => {
    if (isRunning) {
      pause();
      if (currentTimeEntry) {
        await endTimeEntry();
      }
    }

    // Create new time entry
    try {
      const response = await axios.post(`${API}/time-entries?session_id=${currentSession.id}&task_id=${task.id}&timer_type=${task.timer_type}`);
      setCurrentTimeEntry(response.data);
      
      if (task.timer_type === 'timer') {
        setTime(task.timer_duration);
      } else {
        setTime(0);
      }
      
      start();
      
      // Update session to active
      await axios.patch(`${API}/sessions/${currentSession.id}`, {
        is_active: true,
        is_paused: false
      });
      
    } catch (error) {
      console.error('Error starting task:', error);
    }
  };

  const endTimeEntry = async () => {
    if (!currentTimeEntry) return;
    
    try {
      await axios.patch(`${API}/time-entries/${currentTimeEntry.id}`);
      setCurrentTimeEntry(null);
    } catch (error) {
      console.error('Error ending time entry:', error);
    }
  };

  const completeTask = async (task) => {
    if (isRunning) {
      pause();
      if (currentTimeEntry) {
        await endTimeEntry();
      }
    }

    try {
      await axios.patch(`${API}/tasks/${task.id}`, {
        is_completed: true,
        time_spent: task.time_spent + time
      });
      
      // Reload tasks
      await loadSessionTasks(currentSession.id);
      
      // Move to next task
      const nextIndex = currentTaskIndex + 1;
      if (nextIndex < tasks.length) {
        setCurrentTaskIndex(nextIndex);
        await axios.patch(`${API}/sessions/${currentSession.id}`, {
          current_task_index: nextIndex
        });
      } else {
        // Session completed
        await axios.patch(`${API}/sessions/${currentSession.id}`, {
          is_active: false,
          completed_at: new Date().toISOString()
        });
        setView('dashboard');
      }
      
      reset();
    } catch (error) {
      console.error('Error completing task:', error);
    }
  };

  const deleteTask = async (taskId) => {
    if (!window.confirm('Are you sure you want to delete this task?')) return;
    
    try {
      await axios.delete(`${API}/tasks/${taskId}`);
      setTasks(tasks.filter(t => t.id !== taskId));
    } catch (error) {
      console.error('Error deleting task:', error);
    }
  };

  const toggleSessionPause = async () => {
    const newPausedState = !currentSession.is_paused;
    
    try {
      await axios.patch(`${API}/sessions/${currentSession.id}`, {
        is_paused: newPausedState,
        is_active: !newPausedState
      });
      
      setCurrentSession({
        ...currentSession,
        is_paused: newPausedState,
        is_active: !newPausedState
      });
      
      if (newPausedState) {
        pause();
        if (currentTimeEntry) {
          await endTimeEntry();
        }
      }
    } catch (error) {
      console.error('Error toggling session pause:', error);
    }
  };

  const exportSession = async () => {
    try {
      const response = await axios.get(`${API}/sessions/${currentSession.id}/export`);
      const data = response.data;
      
      // Create and download CSV file
      const blob = new Blob([data.csv_data], { type: 'text/csv' });
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `${data.session_name.replace(/\s+/g, '_')}_export.csv`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (error) {
      console.error('Error exporting session:', error);
    }
  };

  const togglePomodoro = async () => {
    try {
      await axios.patch(`${API}/sessions/${currentSession.id}`, {
        pomodoro_enabled: !currentSession.pomodoro_enabled
      });
      setCurrentSession({
        ...currentSession,
        pomodoro_enabled: !currentSession.pomodoro_enabled
      });
    } catch (error) {
      console.error('Error toggling pomodoro:', error);
    }
  };

  const toggleHyperfocus = async () => {
    try {
      await axios.patch(`${API}/sessions/${currentSession.id}`, {
        hyperfocus_mode: !currentSession.hyperfocus_mode
      });
      setCurrentSession({
        ...currentSession,
        hyperfocus_mode: !currentSession.hyperfocus_mode
      });
    } catch (error) {
      console.error('Error toggling hyperfocus:', error);
    }
  };

  if (focusMode && view === 'session' && currentTask) {
    return (
      <div className="focus-mode">
        <div className="focus-header">
          <button onClick={() => setFocusMode(false)} className="exit-focus">
            Exit Focus Mode
          </button>
        </div>
        <div className="focus-content">
          <h1 className="focus-task-title">{currentTask.title}</h1>
          <TimerDisplay
            time={time}
            isRunning={isRunning}
            timerType={currentTask.timer_type}
            onStart={() => startTask(currentTask)}
            onPause={pause}
            onReset={reset}
          />
          <button onClick={() => completeTask(currentTask)} className="focus-complete-btn">
            Complete Task
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="app">
      <header className="app-header">
        <h1>ADHD Task Manager</h1>
        <nav className="nav">
          <button
            className={`nav-item ${view === 'sessions' ? 'nav-item-active' : 'nav-item-inactive'}`}
            onClick={() => setView('sessions')}
          >
            Sessions
          </button>
          {currentSession && (
            <>
              <button
                className={`nav-item ${view === 'session' ? 'nav-item-active' : 'nav-item-inactive'}`}
                onClick={() => setView('session')}
              >
                Current Session
              </button>
              <button
                className={`nav-item ${view === 'dashboard' ? 'nav-item-active' : 'nav-item-inactive'}`}
                onClick={() => setView('dashboard')}
              >
                Dashboard
              </button>
            </>
          )}
        </nav>
      </header>

      <main className="main-content">
        {view === 'sessions' && (
          <div className="sessions-view">
            <div className="view-header">
              <h2>Your Sessions</h2>
              <button onClick={() => setShowNewSession(true)} className="btn-primary">
                New Session
              </button>
            </div>
            
            {showNewSession && (
              <div className="modal-overlay">
                <div className="modal">
                  <h3>Create New Session</h3>
                  <input
                    type="text"
                    placeholder="Session name"
                    value={newSessionName}
                    onChange={(e) => setNewSessionName(e.target.value)}
                    className="input-field"
                  />
                  <div className="modal-actions">
                    <button onClick={createSession} className="btn-primary">Create</button>
                    <button onClick={() => setShowNewSession(false)} className="btn-secondary">Cancel</button>
                  </div>
                </div>
              </div>
            )}

            <div className="sessions-grid">
              {sessions.map(session => (
                <SessionCard
                  key={session.id}
                  session={session}
                  onSelect={selectSession}
                  onDelete={deleteSession}
                />
              ))}
            </div>
          </div>
        )}

        {view === 'session' && currentSession && (
          <div className="session-view">
            <div className="session-header">
              <div>
                <h2>{currentSession.name}</h2>
                <div className="session-controls">
                  <button onClick={toggleSessionPause} className="btn-secondary">
                    {currentSession.is_paused ? 'Resume' : 'Pause'} Session
                  </button>
                  <button onClick={() => setFocusMode(true)} className="btn-primary">
                    Focus Mode
                  </button>
                  <button onClick={exportSession} className="btn-secondary">
                    Export Data
                  </button>
                </div>
              </div>
              <button onClick={() => setShowNewTask(true)} className="btn-primary">
                Add Task
              </button>
            </div>

            <div className="session-content">
              <div className="tasks-section">
                <h3>Tasks</h3>
                {tasks.map((task, index) => (
                  <TaskItem
                    key={task.id}
                    task={task}
                    isActive={index === currentTaskIndex && isRunning}
                    onStart={startTask}
                    onComplete={completeTask}
                    onEdit={() => {}}
                    onDelete={deleteTask}
                  />
                ))}
              </div>

              <div className="sidebar">
                {currentTask && (
                  <TimerDisplay
                    time={time}
                    isRunning={isRunning}
                    timerType={currentTask.timer_type}
                    onStart={() => startTask(currentTask)}
                    onPause={pause}
                    onReset={reset}
                  />
                )}
                
                <PomodoroPanel
                  session={currentSession}
                  onTogglePomodoro={togglePomodoro}
                  onToggleHyperfocus={toggleHyperfocus}
                  onUpdateSettings={(settings) => {
                    axios.patch(`${API}/sessions/${currentSession.id}`, settings);
                  }}
                />
              </div>
            </div>

            {showNewTask && (
              <div className="modal-overlay">
                <div className="modal">
                  <h3>Add New Task</h3>
                  <input
                    type="text"
                    placeholder="Task title"
                    value={newTaskTitle}
                    onChange={(e) => setNewTaskTitle(e.target.value)}
                    className="input-field"
                  />
                  <textarea
                    placeholder="Task description (optional)"
                    value={newTaskDescription}
                    onChange={(e) => setNewTaskDescription(e.target.value)}
                    className="input-field"
                  />
                  <div className="form-row">
                    <select
                      value={newTaskType}
                      onChange={(e) => setNewTaskType(e.target.value)}
                      className="input-field"
                    >
                      <option value="stopwatch">Stopwatch (Open-ended)</option>
                      <option value="timer">Timer (With deadline)</option>
                    </select>
                    {newTaskType === 'timer' && (
                      <input
                        type="number"
                        placeholder="Duration (minutes)"
                        value={newTaskDuration}
                        onChange={(e) => setNewTaskDuration(e.target.value)}
                        className="input-field"
                      />
                    )}
                  </div>
                  <div className="modal-actions">
                    <button onClick={createTask} className="btn-primary">Add Task</button>
                    <button onClick={() => setShowNewTask(false)} className="btn-secondary">Cancel</button>
                  </div>
                </div>
              </div>
            )}
          </div>
        )}

        {view === 'dashboard' && currentSession && (
          <div className="dashboard-view">
            <h2>Session Complete!</h2>
            <div className="stats-grid">
              <div className="stats-card stats-card-total">
                <div className="stat-value">{tasks.length}</div>
                <div className="stat-label">Total Tasks</div>
              </div>
              <div className="stats-card stats-card-completed">
                <div className="stat-value">{tasks.filter(t => t.is_completed).length}</div>
                <div className="stat-label">Completed</div>
              </div>
              <div className="stats-card stats-card-time">
                <div className="stat-value">{formatTime(tasks.reduce((sum, t) => sum + t.time_spent, 0))}</div>
                <div className="stat-label">Total Time</div>
              </div>
            </div>
            
            <div className="completed-tasks">
              <h3>Completed Tasks</h3>
              {tasks.filter(t => t.is_completed).map(task => (
                <div key={task.id} className="completed-task">
                  <h4>{task.title}</h4>
                  <span className="task-time">Time: {formatTime(task.time_spent)}</span>
                </div>
              ))}
            </div>
            
            <div className="dashboard-actions">
              <button onClick={exportSession} className="btn-primary">Export Results</button>
              <button onClick={() => setView('sessions')} className="btn-secondary">Back to Sessions</button>
            </div>
          </div>
        )}
      </main>
    </div>
  );
};

export default App;