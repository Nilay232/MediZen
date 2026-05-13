import React from 'react';
import { NavigationContainer } from '@react-navigation/native';
import { createStackNavigator } from '@react-navigation/stack';
import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';
import { useSelector } from 'react-redux';

// Auth screens
import LoginScreen from '../screens/auth/LoginScreen';
import SignupScreen from '../screens/auth/SignupScreen';
import ForgotPasswordScreen from '../screens/auth/ForgotPasswordScreen';
import OtpScreen from '../screens/auth/OtpScreen';

// Patient screens
import HomeScreen from '../screens/patient/HomeScreen';
import ScanPrescriptionScreen from '../screens/patient/ScanPrescriptionScreen';
import VerifyCameraScreen from '../screens/patient/VerifyCameraScreen';
import AiChatScreen from '../screens/patient/AiChatScreen';
import ProfileScreen from '../screens/patient/ProfileScreen';
import AnalyticsScreen from '../screens/patient/AnalyticsScreen';

// Caregiver screens
import CaregiverDashboardScreen from '../screens/caregiver/DashboardScreen';
import VerificationRequestsScreen from '../screens/caregiver/VerificationRequestsScreen';

// Doctor screens
import DoctorDashboardScreen from '../screens/doctor/DoctorDashboardScreen';

const Stack = createStackNavigator();
const Tab = createBottomTabNavigator();

function PatientTabs() {
  return (
    <Tab.Navigator screenOptions={{ headerShown: false }}>
      <Tab.Screen name="Home" component={HomeScreen} />
      <Tab.Screen name="Scan" component={ScanPrescriptionScreen} />
      <Tab.Screen name="Alerts" component={AlertsScreen} />
      <Tab.Screen name="Profile" component={ProfileScreen} />
    </Tab.Navigator>
  );
}

export default function AppNavigator() {
  const { isAuthenticated, role } = useSelector(state => state.auth);
  return (
    <NavigationContainer>
      <Stack.Navigator screenOptions={{ headerShown: false }}>
        {!isAuthenticated ? (
          <>
            <Stack.Screen name="Login" component={LoginScreen} />
            <Stack.Screen name="Signup" component={SignupScreen} />
            <Stack.Screen name="ForgotPassword" component={ForgotPasswordScreen} />
            <Stack.Screen name="Otp" component={OtpScreen} />
          </>
        ) : (
          <>
            {role === 'patient' && <Stack.Screen name="Patient" component={PatientTabs} />}
            {role === 'caregiver' && <Stack.Screen name="Caregiver" component={CaregiverDashboardScreen} />}
            {role === 'doctor' && <Stack.Screen name="Doctor" component={DoctorDashboardScreen} />}
            <Stack.Screen name="AiChat" component={AiChatScreen} />
            <Stack.Screen name="VerifyCamera" component={VerifyCameraScreen} />
            <Stack.Screen name="VerificationRequests" component={VerificationRequestsScreen} />
            <Stack.Screen name="Analytics" component={AnalyticsScreen} />
          </>
        )}
      </Stack.Navigator>
    </NavigationContainer>
  );
}