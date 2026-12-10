// ImageAdjustment.js
import React, { useState } from 'react';
import { View, Text, TouchableOpacity } from 'react-native';
import Slider from '@react-native-community/slider';
import { Ionicons, MaterialCommunityIcons as Icon } from '@expo/vector-icons';

import ToolLayout from './ToolLayout';
import { isWeb, useImageTool } from './imageApi';
import styles from './styles';

function AdjustmentSlider({ icon, label, value, onValueChange }) {
  return (
    <View style={styles.sliderContainer}>
      <Ionicons name={icon} style={styles.sliderIcon} />
      <Text style={styles.sliderText}>{label}:</Text>
      <Slider
        style={styles.sliderBar}
        minimumValue={-100}
        maximumValue={100}
        step={1}
        value={value}
        minimumTrackTintColor={'#EE5D6C'}
        thumbTintColor={isWeb ? '#EE5D6C' : undefined}
        onValueChange={onValueChange}
        accessibilityLabel={label}
      />
      {isWeb && <Text style={styles.sliderValue}>{Math.round(value)}</Text>}
    </View>
  );
}

function ImageAdjustment() {
  const tool = useImageTool('adjusted');
  const [brightness, setBrightness] = useState(0);
  const [contrast, setContrast] = useState(0);

  return (
    <ToolLayout
      heading="Adjust the Brightness and Contrast of the Image"
      tool={tool}
      resultLabel="Adjusted"
      controls={
        <View>
          <AdjustmentSlider
            icon="sunny-outline"
            label="Brightness"
            value={brightness}
            onValueChange={setBrightness}
          />
          <AdjustmentSlider
            icon="contrast-outline"
            label="Contrast"
            value={contrast}
            onValueChange={setContrast}
          />
          <TouchableOpacity
            onPress={() => tool.run('adjust_image', { brightness, contrast })}
            style={styles.applyAdjustmentsButton}
          >
            <Icon name="auto-fix" style={styles.buttonIcon} />
            <Text style={styles.buttonText}>Apply Adjustments</Text>
          </TouchableOpacity>
        </View>
      }
    />
  );
}

export default ImageAdjustment;
