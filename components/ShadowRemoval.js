// ShadowRemoval.js
import React from 'react';
import { Text, TouchableOpacity } from 'react-native';
import { MaterialCommunityIcons as Icon } from '@expo/vector-icons';

import ToolLayout from './ToolLayout';
import { useImageTool } from './imageApi';
import styles from './styles';

function ShadowRemoval() {
  const tool = useImageTool('deshaded');

  return (
    <ToolLayout
      heading="Pick an Image that contains a Shadow to remove it"
      tool={tool}
      resultLabel="Without the shadow"
      controls={
        <TouchableOpacity onPress={() => tool.run('remove_shadow')} style={styles.deshadeButton}>
          <Icon name="brightness-6" style={styles.buttonIcon} />
          <Text style={styles.buttonText}>Deshade</Text>
        </TouchableOpacity>
      }
    />
  );
}

export default ShadowRemoval;
