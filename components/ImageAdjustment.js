//ImageAdjustment.js
import React, { useState, useEffect } from 'react';
import { View, Text, Image, Alert, TouchableOpacity, ActivityIndicator, SafeAreaView, ScrollView } from 'react-native';
import * as ImagePicker from 'expo-image-picker';
import Slider from '@react-native-community/slider';
import axios from 'axios';
import { encode } from 'base64-arraybuffer';
import * as MediaLibrary from 'expo-media-library';
import * as FileSystem from 'expo-file-system';
import Icon from 'react-native-vector-icons/Ionicons';
import Icons from 'react-native-vector-icons/MaterialCommunityIcons';

import styles from './styles';


function ImageAdjustment() {
    const [selectedImage, setSelectedImage] = useState(null);
    const [processedImage, setProcessedImage] = useState(null);
    const [isLoading, setIsLoading] = useState(false);
    const [brightness, setBrightness] = useState(0);
    const [contrast, setContrast] = useState(0.0);

    useEffect(() => {
        // Check and request permissions on component mount
        const requestMediaLibraryPermission = async () => {
            const { status } = await MediaLibrary.requestPermissionsAsync();
            if (status !== 'granted') {
                console.error('permission is denied')
                return
            }
        };

        requestMediaLibraryPermission();
    }, []);

    const pickImage = async () => {
        const result = await ImagePicker.launchImageLibraryAsync({
            mediaTypes: ImagePicker.MediaTypeOptions.All,
            allowsEditing: true,
            aspect: [4, 3],
            quality: 1,
        });

        if (!result.canceled) {
            setSelectedImage(result.assets[0].uri);
            setProcessedImage(null);
        }
    };

    const deleteImage = () => {
        setSelectedImage(null);
        setProcessedImage(null);
    };

    const handleBrightnessChange = (value) => {
        setBrightness(value);
    };

    const handleContrastChange = (value) => {
        setContrast(value);
    };

    const applyAdjustments = async () => {
        await adjustImage();
    };

    const adjustImage = async () => {
        try {
            setIsLoading(true);

            if (!selectedImage) {
                Alert.alert('Error', 'Please select an image first.');
                setIsLoading(false);
                return;
            }

            const formData = new FormData();
            formData.append('contrast', contrast.toString());
            formData.append('brightness', brightness.toString());
            formData.append('image', {
                uri: selectedImage,
                type: 'image/jpeg',
                name: 'image.jpg',
            });

            // Send the image to the Flask server for adjustment
            const response = await axios.post(
                'http://192.168.1.115:5000/adjust_image',
                formData,
                {
                    headers: {
                        'Content-Type': 'multipart/form-data',
                    },
                    responseType: 'arraybuffer',
                }
            );

            // Convert array buffer to base64-encoded string
            const base64Image = encode(response.data);

            // Set the processed image received from the server
            setProcessedImage({ uri: `data:image/jpeg;base64,${base64Image}` });
            setIsLoading(false);
        } catch (error) {
            setIsLoading(false);
            console.error('Error processing image:', error);
            Alert.alert('Error', 'An error occurred while processing the image.');
        }
    };

    const saveToMediaLibrary = async () => {
        try {
            if (!processedImage) {
                Alert.alert('Error', 'No processed image to save.');
                return;
            }

            const base64Image = processedImage.uri.replace(
                'data:image/jpeg;base64,',
                ''
            );

            // Create a local file with a random name
            const localUri = FileSystem.cacheDirectory + 'processedImage.jpg';

            await FileSystem.writeAsStringAsync(localUri, base64Image, {
                encoding: FileSystem.EncodingType.Base64,
            });

            const asset = await MediaLibrary.createAssetAsync(localUri);

            const album = await MediaLibrary.getAlbumAsync('YourAlbumName');
            if (album === null) {
                await MediaLibrary.createAlbumAsync('YourAlbumName', asset, false);
            } else {
                await MediaLibrary.addAssetsToAlbumAsync([asset], album, false);
            }

            Alert.alert('Success', 'Image saved to album!');
        } catch (error) {
            console.error('Error saving image to media library:', error);
            Alert.alert(
                'Error',
                'An error occurred while saving the image to the album.'
            );
        }
    };

    return (
        <SafeAreaView style={styles.shadowAppContainer}>
            <ScrollView style={styles.scrollView}>
                <Text style={styles.shadowAppHeading}>
                    Adjust the Brightness and Contrast of the Image
                </Text>
                <View style={styles.buttonContainer}>
                    <TouchableOpacity onPress={pickImage} style={styles.pickImageButton}>
                        <Icons
                            name="image-album"
                            style={[
                                styles.buttonIcon
                            ]}
                        />
                        <Text style={styles.buttonText}>Pick an image</Text>
                    </TouchableOpacity>
                    <TouchableOpacity onPress={deleteImage} style={styles.deleteImageButton}>
                        <Icons
                            name="trash-can-outline"
                            style={[
                                styles.buttonIcon
                            ]}
                        />
                        <Text style={styles.buttonText}>Delete Image</Text>
                    </TouchableOpacity>
                </View>
                {selectedImage && (
                    <Image source={{ uri: selectedImage }} style={styles.image} />
                )}
                <View style={styles.sliderContainer}>
                    <Icon
                        name="sunny-outline"
                        style={[
                            styles.sliderIcon,
                        ]}>
                    </Icon>
                    <Text style={styles.sliderText}>Brightness:</Text>
                    <Slider
                        style={styles.sliderBar}
                        minimumValue={-100.0}
                        maximumValue={100.0}
                        step={1}
                        value={contrast}
                        minimumTrackTintColor={'#EE5D6C'}
                        onValueChange={handleContrastChange}
                    />
                </View>
                <View style={styles.sliderContainer}>
                    <Icon
                        name="contrast-outline"
                        style={[
                            styles.sliderIcon,
                        ]}>
                    </Icon>
                    <Text style={styles.sliderText}>Contrast:</Text>
                    <Slider
                        style={styles.sliderBar}
                        minimumValue={-100}
                        maximumValue={100}
                        step={1}
                        value={brightness}
                        minimumTrackTintColor={'#EE5D6C'}
                        onValueChange={handleBrightnessChange}
                    />

                </View>
                <TouchableOpacity onPress={applyAdjustments} style={styles.applyAdjustmentsButton}>
                    <Icons
                        name="auto-fix"
                        style={[
                            styles.buttonIcon
                        ]}
                    />
                    <Text style={styles.buttonText}>Apply Adjustments</Text>
                </TouchableOpacity>
                {processedImage ? (
                    <Image source={{ uri: processedImage.uri }} style={styles.image} />
                ) :
                    <Text> </Text>}
                <TouchableOpacity
                    onPress={saveToMediaLibrary}
                    style={styles.saveButton}
                    disabled={!processedImage}
                >
                    <Icons
                        name="tray-arrow-down"
                        style={[
                            styles.buttonIcon
                        ]}
                    />
                    <Text style={styles.buttonText}>Save to Album</Text>
                </TouchableOpacity>

            </ScrollView>
            {isLoading && (
                <View style={styles.loadingContainer}>
                    <ActivityIndicator size="large" color="#FB9062" />
                </View>
            )}
        </SafeAreaView>
    );
}

export default ImageAdjustment;
