// imageApi.js: what the four screens share. Picking a picture, sending it to the DeShade
// server and saving the result work the same way on Android, iOS and in the browser.
import { useEffect, useState } from 'react';
import { Alert, Platform } from 'react-native';
import axios from 'axios';
import { encode } from 'base64-arraybuffer';
import * as FileSystem from 'expo-file-system';
import * as ImagePicker from 'expo-image-picker';
import * as MediaLibrary from 'expo-media-library';

import { API_URL } from '../config';

export const isWeb = Platform.OS === 'web';

const ALBUM = 'DeShade AI';
const EXTENSIONS = { 'image/png': 'png', 'image/jpeg': 'jpg', 'image/webp': 'webp' };

export function notify(title, message) {
  if (isWeb) {
    window.alert(message ? `${title}\n\n${message}` : title);
  } else {
    Alert.alert(title, message);
  }
}

export async function pickImage() {
  const result = await ImagePicker.launchImageLibraryAsync({
    mediaTypes: ImagePicker.MediaTypeOptions.Images,
    allowsEditing: !isWeb,
    aspect: [4, 3],
    quality: 1,
  });
  if (result.canceled || !result.assets || result.assets.length === 0) {
    return null;
  }
  const { uri, width, height } = result.assets[0];
  return { uri, width, height };
}

async function describeError(error) {
  const response = error.response;
  if (!response) {
    const where = API_URL || (isWeb ? window.location.origin : 'the configured address');
    return `Cannot reach the DeShade server at ${where}. Check that it is running.`;
  }
  try {
    const text = isWeb
      ? await response.data.text()
      : String.fromCharCode(...new Uint8Array(response.data).slice(0, 2000));
    const body = JSON.parse(text);
    if (body.error) {
      return body.error;
    }
  } catch (e) {
    // not a JSON answer
  }
  return `The server answered with status ${response.status}.`;
}

// Sends the picture to one of the server's endpoints and returns the processed picture:
// { uri, type, width, height, seconds }.
export async function processImage(endpoint, image, fields = {}) {
  const form = new FormData();
  Object.entries(fields).forEach(([key, value]) => form.append(key, String(value)));
  if (isWeb) {
    const blob = await (await fetch(image.uri)).blob();
    form.append('image', blob, `image.${EXTENSIONS[blob.type] || 'jpg'}`);
  } else {
    const png = /\.png$/i.test(image.uri);
    form.append('image', {
      uri: image.uri,
      type: png ? 'image/png' : 'image/jpeg',
      name: png ? 'image.png' : 'image.jpg',
    });
  }

  let response;
  try {
    response = await axios.post(`${API_URL}/${endpoint}`, form, {
      headers: isWeb ? {} : { 'Content-Type': 'multipart/form-data' },
      responseType: isWeb ? 'blob' : 'arraybuffer',
      timeout: 180000,
    });
  } catch (error) {
    throw new Error(await describeError(error));
  }

  const type = String(response.headers['content-type'] || 'image/png').split(';')[0];
  const [width, height] = String(response.headers['x-image-size'] || '').split('x').map(Number);
  const uri = isWeb
    ? URL.createObjectURL(response.data)
    : `data:${type};base64,${encode(response.data)}`;
  return {
    uri,
    type,
    width: width || image.width,
    height: height || image.height,
    seconds: Number(response.headers['x-processing-time']) / 1000,
  };
}

// In the browser the picture is downloaded; on a phone it goes to the "DeShade AI" album.
export async function saveImage(image, baseName) {
  const fileName = `${baseName}.${EXTENSIONS[image.type] || 'png'}`;
  if (isWeb) {
    const link = document.createElement('a');
    link.href = image.uri;
    link.download = fileName;
    document.body.appendChild(link);
    link.click();
    link.remove();
    return;
  }
  const { status } = await MediaLibrary.requestPermissionsAsync();
  if (status !== 'granted') {
    throw new Error('Allow DeShade AI to access your photos to save the image.');
  }
  const localUri = `${FileSystem.cacheDirectory}${Date.now()}-${fileName}`;
  await FileSystem.writeAsStringAsync(localUri, image.uri.slice(image.uri.indexOf(',') + 1), {
    encoding: FileSystem.EncodingType.Base64,
  });
  const asset = await MediaLibrary.createAssetAsync(localUri);
  const album = await MediaLibrary.getAlbumAsync(ALBUM);
  if (album === null) {
    await MediaLibrary.createAlbumAsync(ALBUM, asset, false);
  } else {
    await MediaLibrary.addAssetsToAlbumAsync([asset], album, false);
  }
}

// State and actions of one screen: the picked picture, the processed one and the spinner.
export function useImageTool(saveName) {
  const [selectedImage, setSelectedImage] = useState(null);
  const [processedImage, setProcessedImage] = useState(null);
  const [isLoading, setIsLoading] = useState(false);

  // The browser keeps each processed picture in memory until its address is released.
  useEffect(
    () => () => {
      if (isWeb && processedImage && processedImage.uri.startsWith('blob:')) {
        URL.revokeObjectURL(processedImage.uri);
      }
    },
    [processedImage]
  );

  const pick = async () => {
    try {
      const image = await pickImage();
      if (image) {
        setSelectedImage(image);
        setProcessedImage(null);
      }
    } catch (error) {
      console.error('Error picking image:', error);
      notify('Error', 'The picture could not be opened.');
    }
  };

  const clear = () => {
    setSelectedImage(null);
    setProcessedImage(null);
  };

  const run = async (endpoint, fields) => {
    if (!selectedImage) {
      notify('Error', 'Please select an image first.');
      return;
    }
    setIsLoading(true);
    try {
      setProcessedImage(await processImage(endpoint, selectedImage, fields));
    } catch (error) {
      console.error('Error processing image:', error);
      notify('Error', error.message);
    } finally {
      setIsLoading(false);
    }
  };

  const save = async () => {
    if (!processedImage) {
      notify('Error', 'No processed image to save.');
      return;
    }
    try {
      await saveImage(processedImage, saveName);
      if (!isWeb) {
        notify('Success', 'Image saved to album!');
      }
    } catch (error) {
      console.error('Error saving image:', error);
      notify('Error', error.message || 'An error occurred while saving the image.');
    }
  };

  return { selectedImage, processedImage, isLoading, pick, clear, run, save };
}
