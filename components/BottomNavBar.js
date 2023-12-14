// BottomNavBar.js
import { React, useState } from 'react';
import { View, TouchableOpacity, Text } from 'react-native';
import Icon from 'react-native-vector-icons/MaterialIcons'; // You can choose any icon library you prefer
import styles from './styles';
import { SafeAreaView } from 'react-native-safe-area-context';

const BottomNavBar = ({ activeTab, setActiveTab }) => {
  return (
    <SafeAreaView style={styles.bottomNavBarContainer}>
      <TouchableOpacity
        onPress={() => setActiveTab('shadowRemoval')}
        style={[styles.bottomNavBarButton]}
      >
        <Icon
          name="photo"
          style={[
            styles.buttonIcon,
            activeTab === 'shadowRemoval' && styles.activeButtonIcon,
          ]}
        />
        <Text
          style={[
            styles.bottomNavBarButtonText,
            activeTab === 'shadowRemoval' && styles.activeButtonText,
          ]}
        >
          Shadow Removal
        </Text>
      </TouchableOpacity>

      <TouchableOpacity
        onPress={() => setActiveTab('backgroundRemoval')}
        style={[
          styles.bottomNavBarButton]}
      >
        <Icon
          name="delete"
          style={[
            styles.buttonIcon,
            activeTab === 'backgroundRemoval' && styles.activeButtonIcon,
          ]}
        />
        <Text
          style={[
            styles.bottomNavBarButtonText,
            activeTab === 'backgroundRemoval' && styles.activeButtonText,
          ]}
        >
          Background Removal
        </Text>
      </TouchableOpacity>

      <TouchableOpacity
        onPress={() => setActiveTab('imageAdjustment')}
        style={[
          styles.bottomNavBarButton,
          activeTab === 'imageAdjustment' && styles.activeButton,
        ]}
      >
        <Icon
          name="adjust"
          style={[
            styles.buttonIcon,
            activeTab === 'imageAdjustment' && styles.activeButtonIcon,
          ]}
        />
        <Text
          style={[
            styles.bottomNavBarButtonText,
            activeTab === 'imageAdjustment' && styles.activeButtonText,
          ]}
        >
          Image Adjustment
        </Text>
      </TouchableOpacity>
    </SafeAreaView>
  );
};

export default BottomNavBar;