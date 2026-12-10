// config.js: where the DeShade server runs.
import { Platform } from 'react-native';

function defaultApiUrl() {
  if (Platform.OS !== 'web') {
    // The phone reaches the server over the local network: use your computer's address.
    return 'http://192.168.1.115:5000';
  }
  if (__DEV__) {
    // `npm run web` serves the app on port 8081 and the server listens on port 5000.
    return `${window.location.protocol}//${window.location.hostname}:5000`;
  }
  // The built web app (`npm run build:web`) is served by the DeShade server itself.
  return '';
}

// To use another server, set EXPO_PUBLIC_API_URL, e.g. EXPO_PUBLIC_API_URL=http://10.0.0.5:5000
export const API_URL = (process.env.EXPO_PUBLIC_API_URL || defaultApiUrl()).replace(/\/+$/, '');
