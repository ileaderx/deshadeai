import React, { useState } from 'react';
import { View, Text, Image, Button, Alert, StyleSheet, TouchableOpacity, ActivityIndicator } from 'react-native';
import * as ImagePicker from 'expo-image-picker';
import axios from 'axios';
import { encode, decode } from 'base64-arraybuffer';

const styles = StyleSheet.create({
  container: {
    flex: 1,
    width: "100%",
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: "#ADD8ED"
  },
  button1: {
    backgroundColor: '#FB9062',
    padding: 12,
    borderRadius: 5,
    margin: 10,

  },
  button2: {
    backgroundColor: '#FB9062',
    padding: 12,
    borderRadius: 5,
    margin: 10,

  },
  button3: {
    backgroundColor: '#EE5D6C',
    padding: 12,
    borderRadius: 5,
    margin: 10,
  },
  button4: {
    backgroundColor: '#EE5D6C',
    padding: 12,
    borderRadius: 5,
    margin: 10,
  },
  buttonText: {
    color: 'white',
    fontSize: 18,
    fontWeight: 'bold',
  },
  buttonContainer: {
    flexDirection: 'row', // Display buttons in a row
  },
  image: {
    width: 200,
    height: 200,
    resizeMode: 'cover',
    margin: 25,
    borderWidth: 3,
    borderRadius: 10,
    borderColor: '#FB9062',
    padding: 5,
  },
  loadingContainer: {
    position: 'absolute',
    width: "100%",
    height: "100%",
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: 'rgba(0, 0, 0, 0.5)',
  },
  heading: {
    color: 'white',
    fontSize: 20,
    fontWeight: 'bold',
    marginBottom: 20,
    textAlign: 'center',
    textShadowColor: '#EE5D6C', // Color of the text stroke
    textShadowOffset: { width: 1, height: 1 }, // Offset of the stroke
    textShadowRadius: 2,
  }
});

function App() {
  const [selectedImage, setSelectedImage] = useState(null);
  const [processedImage, setProcessedImage] = useState(null);
  const [isLoading, setIsLoading] = useState(false);

  const pickImage = async () => {
    const result = await ImagePicker.launchImageLibraryAsync({
      mediaTypes: ImagePicker.MediaTypeOptions.All,
      allowsEditing: true,
      aspect: [4, 3],
      quality: 1
    });

    if (!result.canceled) {
      setSelectedImage(result.uri);
      setProcessedImage(null); // Clear processed image when a new image is selected
    }
  };

  const deleteImage = () => {
    setSelectedImage(null);
    setProcessedImage(null);
  };

  const processImage = async () => {
    try {
      setIsLoading(true);
      if (!selectedImage) {
        Alert.alert('Error', 'Please select an image first.');
        setIsLoading(false);
        return;
      }

      const formData = new FormData();
      formData.append('image', {
        uri: selectedImage,
        type: 'image/jpeg', // Adjust the image type as needed
        name: 'image.jpg',
      });

      // Send the image to the Flask server for processing
      const response = await axios.post(
        'http://192.168.1.124:5000/remove_bg',
        formData,
        {
          headers: {
            'Content-Type': 'multipart/form-data',
            'X-API-Key': 'SRzTixPNp5KCMTxe834KRR6B',
          },
          responseType: 'arraybuffer', // Expect binary data
        }
      );

      // Decode the binary data to a base64-encoded string
      const base64Image = encode(response.data);
      /* const base64Image = btoa(
        new Uint8Array(response.data).reduce((data, byte) => data + String.fromCharCode(byte), '')
      ); */

      // Set the processed image received from the server
      setProcessedImage({ uri: `data:image/jpeg;base64,${base64Image}` });
      setIsLoading(false);
    } catch (error) {
      setIsLoading(false);
      console.error('Error processing image:', error);
      Alert.alert('Error', 'An error occurred while processing the image.');
    }

  };

  return (
    <View style={styles.container}>
      <Text style={styles.heading}>Pick an Image that contains a Shadow, or a background to remove it</Text>
      <View style={styles.buttonContainer}>
        <TouchableOpacity onPress={pickImage} style={styles.button1}>
          <Text style={styles.buttonText}>Pick an image</Text>
        </TouchableOpacity>
        <TouchableOpacity onPress={deleteImage} style={styles.button2}>
          <Text style={styles.buttonText}>Delete Image</Text>
        </TouchableOpacity>
      </View>
      {selectedImage && (
        <Image source={{ uri: selectedImage }} style={styles.image} />
      )}
      <View style={styles.buttonContainer}>
        <TouchableOpacity onPress={processImage} style={styles.button3}>
          <Text style={styles.buttonText}>Remove BG</Text>
        </TouchableOpacity>
        <TouchableOpacity /* onPress={processImage} */ style={styles.button4}>
          <Text style={styles.buttonText}>Deshade</Text>
        </TouchableOpacity>
      </View>
      {processedImage && (
        <Image source={{ uri: `${processedImage.uri}` }} style={styles.image} />
      )}
      {isLoading && (
        <View style={styles.loadingContainer}>
          <ActivityIndicator size="large" color="#FB9062" />
        </View>
      )}
    </View>
  );
}

export default App;
