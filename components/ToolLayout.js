// ToolLayout.js: the layout shared by the four screens (pick, preview, process, save).
import React from 'react';
import {
  View,
  Text,
  Image,
  TouchableOpacity,
  ActivityIndicator,
  SafeAreaView,
  ScrollView,
  useWindowDimensions,
} from 'react-native';
import { MaterialCommunityIcons as Icon } from '@expo/vector-icons';

import { isWeb } from './imageApi';
import styles from './styles';

function Preview({ image, label }) {
  if (!isWeb) {
    return <Image source={{ uri: image.uri }} style={styles.image} />;
  }
  const ratio = image.width > 0 && image.height > 0 ? image.width / image.height : 4 / 3;
  return (
    <View style={styles.previewCard}>
      <Text style={styles.previewLabel}>{label}</Text>
      <Image
        source={{ uri: image.uri }}
        style={[styles.image, { aspectRatio: ratio }]}
        resizeMode="contain"
        accessibilityLabel={label}
      />
    </View>
  );
}

function ResultInfo({ image }) {
  if (!isWeb || !image.width) {
    return null;
  }
  const time = Number.isFinite(image.seconds) ? ` · ${image.seconds.toFixed(2)} s on the server` : '';
  return (
    <Text style={styles.resultInfo}>
      {image.width} × {image.height} px{time}
    </Text>
  );
}

export default function ToolLayout({ heading, tool, controls, resultLabel = 'Result' }) {
  const { width } = useWindowDimensions();
  const wide = isWeb && width >= 900;
  const { selectedImage, processedImage, isLoading, pick, clear, save } = tool;

  const original = selectedImage ? <Preview image={selectedImage} label="Original" /> : null;
  let result = <Text> </Text>;
  if (processedImage) {
    result = <Preview image={processedImage} label={resultLabel} />;
  } else if (wide && selectedImage) {
    result = (
      <View style={styles.previewPlaceholder}>
        <Text style={styles.previewLabel}>The result appears here</Text>
      </View>
    );
  }

  return (
    <SafeAreaView style={styles.shadowAppContainer}>
      <ScrollView style={styles.scrollView} contentContainerStyle={styles.scrollContent}>
        <View style={styles.page}>
          <Text style={styles.shadowAppHeading}>{heading}</Text>
          <View style={styles.buttonContainer}>
            <TouchableOpacity onPress={pick} style={styles.pickImageButton}>
              <Icon name="image-album" style={styles.buttonIcon} />
              <Text style={styles.buttonText}>Pick an image</Text>
            </TouchableOpacity>
            <TouchableOpacity onPress={clear} style={styles.deleteImageButton}>
              <Icon name="trash-can-outline" style={styles.buttonIcon} />
              <Text style={styles.buttonText}>Delete Image</Text>
            </TouchableOpacity>
          </View>
          {wide ? (
            <>
              {controls}
              {original && (
                <View style={styles.previewRow}>
                  <View style={styles.previewColumn}>{original}</View>
                  <View style={styles.previewColumn}>{result}</View>
                </View>
              )}
            </>
          ) : (
            <>
              {original}
              {controls}
              {result}
            </>
          )}
          {processedImage && <ResultInfo image={processedImage} />}
          <TouchableOpacity
            onPress={save}
            style={[styles.saveButton, isWeb && !processedImage && styles.disabledButton]}
            disabled={!processedImage}
          >
            <Icon name="tray-arrow-down" style={styles.buttonIcon} />
            <Text style={styles.buttonText}>{isWeb ? 'Download' : 'Save to Album'}</Text>
          </TouchableOpacity>
        </View>
      </ScrollView>
      {isLoading && (
        <View style={styles.loadingContainer}>
          <ActivityIndicator size="large" color="#FB9062" />
        </View>
      )}
    </SafeAreaView>
  );
}
