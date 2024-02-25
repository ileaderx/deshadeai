// ImageFilters.js
import React, { useState, useEffect } from 'react';
import {
    View,
    Text,
    Image,
    Alert,
    TouchableOpacity,
    ActivityIndicator,
    SafeAreaView,
    ScrollView,
    FlatList,
} from 'react-native';
import * as ImagePicker from 'expo-image-picker';
import Slider from '@react-native-community/slider';
import axios from 'axios';
import { encode } from 'base64-arraybuffer';
import * as MediaLibrary from 'expo-media-library';
import * as FileSystem from 'expo-file-system';
import Icon from 'react-native-vector-icons/MaterialCommunityIcons';

import FilterItem from './FilterItem'; // Import the new FilterItem component
import styles from './styles';

import previewGrayscale from '../assets/g1.jpg';
import previewSepia from '../assets/s1.jpg';
import previewClarendon from '../assets/c1.jpg';
import previewValencia from '../assets/v1.jpg';
import previewXpro from '../assets/x1.jpg';
import previewLark from '../assets/l1.jpg';
import previewJuno from '../assets/j1.jpg';
import previewGingham from '../assets/g2.jpg';

// Import other filter previews as needed

const filterData = [
    { name: 'G1', type: 'grayscale', previewImage: previewGrayscale },
    { name: 'S1', type: 'sepia', previewImage: previewSepia },
    { name: 'C1', type: 'clarendon', previewImage: previewClarendon },
    { name: 'V1', type: 'valencia', previewImage: previewValencia },
    { name: 'X1', type: 'xpro', previewImage: previewXpro },
    { name: 'L1', type: 'lark', previewImage: previewLark },
    { name: 'J1', type: 'juno', previewImage: previewJuno },
    { name: 'G2', type: 'gingham', previewImage: previewGingham },
    // Add other filter objects with their respective preview images
];

function ImageFilters() {
    const [selectedImage, setSelectedImage] = useState(null);
    const [processedImage, setProcessedImage] = useState(null);
    const [isLoading, setIsLoading] = useState(false);

    useEffect(() => {
        // Check and request permissions on component mount
        const requestMediaLibraryPermission = async () => {
            const { status } = await MediaLibrary.requestPermissionsAsync();
            if (status !== 'granted') {
                console.error('permission is denied');
                return;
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

    const applyFilter = async (filterType) => {
        try {
            setIsLoading(true);

            if (!selectedImage) {
                Alert.alert('Error', 'Please select an image first.');
                setIsLoading(false);
                return;
            }

            const formData = new FormData();
            formData.append('filter', filterType);
            formData.append('image', {
                uri: selectedImage,
                type: 'image/jpeg',
                name: 'image.jpg',
            });

            const response = await axios.post(
                'http://192.168.1.115:5000/apply_filter',
                formData,
                {
                    headers: {
                        'Content-Type': 'multipart/form-data',
                    },
                    responseType: 'arraybuffer',
                }
            );

            const base64Image = encode(response.data);
            setProcessedImage({ uri: `data:image/jpeg;base64,${base64Image}` });

            setIsLoading(false);
        } catch (error) {
            setIsLoading(false);
            console.error('Error processing image:', error);
            // Handle error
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

    const renderFilterItem = ({ item }) => (
        <FilterItem
            filter={item}
            onPress={applyFilter}
            previewImage={item.previewImage}
        />
    );

    return (
        <SafeAreaView style={styles.shadowAppContainer}>
            <ScrollView style={styles.scrollView}>
                <Text style={styles.shadowAppHeading}>
                    Apply some filters to images
                </Text>
                <View style={styles.buttonContainer}>
                    <TouchableOpacity onPress={pickImage} style={styles.pickImageButton}>
                        <Icon
                            name="image-album"
                            style={[
                                styles.buttonIcon
                            ]}
                        />
                        <Text style={styles.buttonText}>Pick an image</Text>
                    </TouchableOpacity>
                    <TouchableOpacity
                        onPress={deleteImage}
                        style={styles.deleteImageButton}
                    >
                        <Icon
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

                <FlatList
                    horizontal
                    data={filterData}
                    renderItem={renderFilterItem}
                    keyExtractor={(item) => item.type}
                />

                {processedImage ? (
                    <Image source={{ uri: processedImage.uri }} style={styles.image} />
                ) : (
                    <Text> </Text>
                )}
                <TouchableOpacity
                    onPress={saveToMediaLibrary}
                    style={styles.saveButton}
                    disabled={!processedImage}
                >
                    <Icon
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

export default ImageFilters;
