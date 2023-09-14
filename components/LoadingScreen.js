// LoadingScreen.js
import React from 'react';
import { View, Text, StyleSheet, Image } from 'react-native';
import { Bar } from 'react-native-progress'; // Import Bar from react-native-progress

const LoadingScreen = ({ progress }) => {
  return (
    <View style={styles.container}>
      <Text style={styles.h1}>DeShade AI</Text>
      <Text style={styles.h3}>Remove Shadows and {'\n'} Backgrounds From Images</Text>
      <Image source={require('../assets/DeshadeAI-logo.png')} style={styles.logo} />
      <Text style={styles.heading}>Thing are Loading...</Text>
      {/* Use the Bar component to display the loading progress */}
      <Bar progress={progress} width={200} height={10} color="#FB9062" />
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: "#ADD8ED"
  },
  logo: {
    width: 100, // Adjust the width and height as needed
    height: 100,
    marginBottom: 20, // Add some margin to separate the logo from the loading bar
  },
  h1:{
    color: 'white',
    fontSize: 32,
    fontWeight: 'bold',
    margin: 20,
    textAlign: 'center',
    textShadowColor: '#FB9062', // Color of the text stroke
    textShadowOffset: { width: 1, height: 1 }, // Offset of the stroke
    textShadowRadius: 2,
  },
  h3:{
    color: 'white',
    fontSize: 18,
    fontWeight: 'bold',
    marginTop: 10,
    marginBottom: 20,
    textAlign: 'center',
    textShadowColor: '#FB9062', // Color of the text stroke
    textShadowOffset: { width: 1, height: 1 }, // Offset of the stroke
    textShadowRadius: 2,
  },
  heading: {
    color: 'white',
    fontSize: 20,
    fontWeight: 'bold',
    marginTop: 10,
    marginBottom: 25,
    textAlign: 'center',
    textShadowColor: '#FB9062', // Color of the text stroke
    textShadowOffset: { width: 1, height: 1 }, // Offset of the stroke
    textShadowRadius: 2,
  }
});

export default LoadingScreen;
