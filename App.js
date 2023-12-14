// App.js
import React, { useState } from 'react';
import { SafeAreaView } from 'react-native-safe-area-context';

import BottomNavBar from './components/BottomNavBar';
import ShadowRemoval from './components/ShadowRemoval';
import BackgroundRemoval from './components/BackgroundRemoval';
import ImageAdjustment from './components/ImageAdjustment';

const App = () => {
  const [activeTab, setActiveTab] = useState('shadowRemoval');

  return (
    <SafeAreaView style={{ flex: 1 }}>
      {activeTab === 'shadowRemoval' && <ShadowRemoval />}
      {activeTab === 'backgroundRemoval' && <BackgroundRemoval />}
      {activeTab === 'imageAdjustment' && <ImageAdjustment />}
      <BottomNavBar activeTab={activeTab} setActiveTab={setActiveTab} />
    </SafeAreaView>
  );
};

export default App;
