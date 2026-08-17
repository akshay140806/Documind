# Automated Robotic Workcell ISO 10218-1 Safety Guidelines

## 1. Optical Perimeter Safeguarding
All 6-axis articulated robotic arms must operate within an enclosed light-curtain zone (Category 4 / PL e safety rating). Interruption of optical beam arrays initiates immediate Category 0 emergency stop within 80 milliseconds.

## 2. Collaborative Speed and Separation Monitoring (SSM)
When operators enter the monitored collaborative zone, robot velocity is automatically throttled from 2.5 m/s to 0.25 m/s. If the operator approaches within 0.75 meters, all actuator motion is locked with electro-mechanical brakes.

## 3. Torque Limiters & Collision Detection
Joint torque sensors must trigger collision recovery if resistive torque exceeds 15 Nm over nominal profile for > 20 ms. Recovery mode moves the end-effector in reverse trajectory by 50 mm to prevent pinch injuries.
