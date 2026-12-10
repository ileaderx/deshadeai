// LoadingScreen.js
import React from 'react';
import { Text, Image, SafeAreaView } from 'react-native';
import { Bar } from 'react-native-progress';

import styles from './styles'


const LoadingScreen = ({ progress }) => {
  return (
    <SafeAreaView style={styles.loadingScreenContainer}>
      <Text style={styles.h1}>DeShade AI</Text>
      <Text style={styles.h3}>Remove Shadows and {'\n'} Backgrounds From Images</Text>
      <Image source={require('../assets/DeshadeAI-logo.png')} style={styles.logo} />
      <Text style={styles.loadingScreenHeading}>Things are Loading...</Text>
      <Bar progress={progress} width={200} height={10} color="#FB9062" />
    </SafeAreaView>
  );
};


export default LoadingScreen;
