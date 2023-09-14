import { StatusBar } from 'expo-status-bar';
import React, { useState, useEffect } from 'react';
import { StyleSheet, Text, View } from 'react-native';
import ShadowRemovalApp from './components/ShadowRemovalApp';
import LoadingScreen from './components/LoadingScreen';

export default function App() {
  const [isLoading, setIsLoading] = useState(true);
  const [loadingProgress, setLoadingProgress] = useState(0);

  useEffect(() => {
    // Simulate an asynchronous operation (e.g., data loading) using useEffect
    const simulateLoading = () => {
      const totalSteps = 100; // Adjust the total number of loading steps as needed

      const loadingInterval = setInterval(() => {
        setLoadingProgress((prevProgress) => {
          if (prevProgress < totalSteps) {
            return prevProgress + 2;
          } else {
            clearInterval(loadingInterval);
            setIsLoading(false); // Set isLoading to false when loading is complete
            return prevProgress;
          }
        });
      }, 30); // Adjust the interval and totalSteps for the desired loading duration
    };

    simulateLoading();
  }, []);

  return (
    <View style={styles.container}>
      {isLoading ? (
        <LoadingScreen progress={loadingProgress / 100} />
      ) : (
    <View style={styles.container}>
      <StatusBar style="auto" />
      <ShadowRemovalApp/>
    </View>
    )}
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#ADD8ED',
    alignItems: 'center',
    justifyContent: 'center',
  },
});
