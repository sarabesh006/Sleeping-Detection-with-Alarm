# Sleeping Detection with Alarm System

## 1. Project Overview

The **Sleeping Detection with Alarm System** is a Python-based computer vision project designed to detect prolonged eye closure using a webcam. The system monitors eye movements in real time and activates an alarm when the eyes remain closed beyond a predefined time threshold.

This project demonstrates how computer vision and image processing can be used to build a real-time monitoring and alert system.

## 2. Project Objectives

- Detect a person's face using a webcam.
- Monitor eye movements in real time.
- Identify whether the eyes are open or closed.
- Calculate the duration of eye closure.
- Activate an alarm when prolonged eye closure is detected.
- Provide real-time alerts to improve awareness.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| OpenCV | Image processing and webcam access |
| NumPy | Numerical calculations |
| MediaPipe | Facial landmark detection (if implemented) |
| Webcam | Real-time video input |
| Alarm Sound | Audio alert generation |

## 4. System Requirements

### Hardware Requirements

- Computer or Laptop
- Built-in or External Webcam
- Minimum 4 GB RAM
- Processor: Intel Core i3 or equivalent

### Software Requirements

- Python 3.x
- Visual Studio Code / PyCharm
- OpenCV
- NumPy
- Additional libraries required by the implementation

## 5. How It Works

The system follows these steps:

1. **Webcam Initialization:** Connects to the webcam and captures video.
2. **Face Detection:** Identifies the person's face.
3. **Eye Detection:** Locates the eye region using the selected detection technique.
4. **Eye Monitoring:** Checks whether the eyes are open or closed.
5. **Duration Calculation:** Measures how long the eyes remain closed.
6. **Threshold Checking:** Compares the closure duration with a predefined threshold.
7. **Alarm Activation:** Triggers an alarm when prolonged eye closure is detected.
8. **Continuous Monitoring:** Continues monitoring until the application is closed.

## 6. Project Workflow

```text
       START
         |
         v
   Initialize Webcam
         |
         v
   Capture Video Frame
         |
         v
     Detect Face
         |
         v
     Detect Eyes
         |
         v
   Are Eyes Closed?
      /       \
    No         Yes
    |           |
    v           v
 Continue   Calculate Duration
 Monitoring      |
                 v
          Check Threshold
                 |
                 v
       Is Threshold Exceeded?
             /       \
           No         Yes
           |           |
           v           v
       Continue    Activate Alarm
      Monitoring       |
                       v
                 Display Alert
                       |
                       v
                 Continue Monitoring
```

## 7. Installation and Setup

### Step 1: Clone the Repository

```bash
git clone https://github.com/your-username/Sleeping-Detection-with-Alarm.git
```

### Step 2: Navigate to the Project Folder

```bash
cd Sleeping-Detection-with-Alarm
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

Activate the environment on Windows:

```bash
venv\Scripts\activate
```

### Step 4: Install Dependencies

```bash
pip install opencv-python numpy
```

Install any additional dependencies required by your project.

### Step 5: Run the Application

```bash
python main.py
```

## 8. Expected Output

| Condition | System Response |
|---|---|
| Webcam initialized | Camera starts |
| Face detected | Monitoring begins |
| Eyes open | Normal monitoring |
| Eyes briefly closed | Monitoring continues |
| Eyes closed for a prolonged duration | Alarm activated |
| Application closed | Camera released |

## 9. Key Features

- Real-time webcam monitoring.
- Automatic eye closure detection.
- Duration-based alert mechanism.
- Audio alarm notification.
- Computer vision-based processing.
- Simple and user-friendly implementation.

## 10. Applications

- Driver drowsiness monitoring prototypes.
- Student alertness monitoring.
- Workplace alertness assistance.
- Real-time fatigue monitoring research.
- Computer vision learning applications.

## 11. Limitations

- Detection accuracy depends on camera quality.
- Poor lighting may affect detection.
- Glasses and reflections can impact eye detection.
- Camera positioning may influence results.
- Eye closure alone cannot confirm that a person is sleeping.
- This project is an educational prototype, not a certified medical or vehicle safety system.

## 12. Future Enhancements

- AI-based drowsiness classification.
- Yawning detection.
- Head movement detection.
- Voice-based warning notifications.
- Mobile application integration.
- Detection history and report generation.
- Improved accuracy under different lighting conditions.

## 13. Learning Outcomes

Through this project, the following concepts can be explored:

- Python programming.
- Computer Vision.
- OpenCV image processing.
- Real-time webcam integration.
- Facial landmark detection.
- Eye-state detection.
- Alarm and notification systems.
- AI and automation concepts.

## 14. Author

**Name:** Sachin Sarabesh

**Project:** Sleeping Detection with Alarm System

**Domain:** Python | Computer Vision | Artificial Intelligence

**GitHub:** https://github.com/your-username

## 15. Conclusion

The Sleeping Detection with Alarm System demonstrates the practical application of computer vision in real-time monitoring. By detecting prolonged eye closure and generating an alarm, the project provides a foundation for developing intelligent alert systems.

This project is a useful learning experience in Python programming, image processing, and computer vision.

---

**If you find this project useful, consider giving the repository a Star.**
