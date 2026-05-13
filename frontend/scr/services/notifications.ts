import messaging from '@react-native-firebase/messaging';
import notifee from '@notifee/react-native';
import api from '../api/client';

export async function requestUserPermission() {
  const authStatus = await messaging().requestPermission();
  return authStatus === messaging.AuthorizationStatus.AUTHORIZED;
}

export async function getFcmToken() {
  const token = await messaging().getToken();
  await api.post('/users/fcm-token/', { token });
  return token;
}

messaging().onMessage(async (remoteMessage) => {
  await notifee.displayNotification({
    title: remoteMessage.notification?.title,
    body: remoteMessage.notification?.body,
    data: remoteMessage.data,
  });
});