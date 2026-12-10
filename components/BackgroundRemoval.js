// BackgroundRemoval.js
import React from 'react';
import { Text, TouchableOpacity } from 'react-native';
import { MaterialCommunityIcons as Icon } from '@expo/vector-icons';

import ToolLayout from './ToolLayout';
import { useImageTool } from './imageApi';
import styles from './styles';

function BackgroundRemoval() {
  const tool = useImageTool('no-background');

  return (
    <ToolLayout
      heading="Pick an Image that you want to remove its background"
      tool={tool}
      resultLabel="Without the background"
      controls={
        <TouchableOpacity onPress={() => tool.run('remove_bg')} style={styles.bgRemovalButton}>
          <Icon name="image-minus" style={styles.buttonIcon} />
          <Text style={styles.buttonText}>Remove BG</Text>
        </TouchableOpacity>
      }
    />
  );
}

export default BackgroundRemoval;
