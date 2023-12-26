// App.js
import { useState, useEffect } from 'react';
import { SafeAreaView } from 'react-native';

import BottomNavBar from './components/BottomNavBar';
import ShadowRemoval from './components/ShadowRemoval';
import BackgroundRemoval from './components/BackgroundRemoval';
import ImageAdjustment from './components/ImageAdjustment';
import LoadingScreen from './components/LoadingScreen';
import ImageFilters from './components/ImageFilters'


const App = () => {
  const [activeTab, setActiveTab] = useState('shadowRemoval');
  const [isLoading, setIsLoading] = useState(true);
  const [loadingProgress, setLoadingProgress] = useState(0);

  useEffect(() => {
    // Simulate an asynchronous operation (e.g., data loading) using useEffect
    const simulateLoading = () => {
      const totalSteps = 100; // Adjust the total number of loading steps as needed

      const loadingInterval = setInterval(() => {
        setLoadingProgress((prevProgress) => {
          if (prevProgress < totalSteps) {
            return prevProgress + 1.5;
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
    <SafeAreaView style={{ flex: 1 }}>
      {isLoading ? (
        <LoadingScreen progress={loadingProgress / 100}/>
      ) : (
        <>
      {activeTab === 'shadowRemoval' && <ShadowRemoval />}
      {activeTab === 'backgroundRemoval' && <BackgroundRemoval />}
      {activeTab === 'imageAdjustment' && <ImageAdjustment />}
      {activeTab === 'imageFilters' && <ImageFilters />}
      <BottomNavBar activeTab={activeTab} setActiveTab={setActiveTab} />
      </>
      )}
    </SafeAreaView>
  );
};

export default App;
