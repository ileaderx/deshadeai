// LoadingScreen.js
import React from 'react';
import { View, Text, Image } from 'react-native';
import { Bar } from 'react-native-progress'; // Import Bar from react-native-progress
import styles from './styles'

const LoadingScreen = ({ progress }) => {
  return (
    <View style={styles.loadingScreenContainer}>
      <Text style={styles.h1}>DeShade AI</Text>
      <Text style={styles.h3}>Remove Shadows and {'\n'} Backgrounds From Images</Text>
      <Image source={require('../assets/DeshadeAI-logo.png')} style={styles.logo} />
      <Text style={styles.loadingScreenHeading}>Thing are Loading...</Text>
      {/* Use the Bar component to display the loading progress */}
      <Bar progress={progress} width={200} height={10} color="#FB9062" />
    </View>
  );
};


export default LoadingScreen;
