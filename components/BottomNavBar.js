// BottomNavBar.js
import { React } from 'react';
import { TouchableOpacity, Text, SafeAreaView } from 'react-native';
import Icon from 'react-native-vector-icons/MaterialCommunityIcons'; // You can choose any icon library you prefer
import styles from './styles';

const BottomNavBar = ({ activeTab, setActiveTab }) => {
  return (
    <SafeAreaView style={styles.bottomNavBarContainer}>
      <TouchableOpacity
        onPress={() => setActiveTab('shadowRemoval')}
        style={[styles.bottomNavBarButton]}
      >
        <Icon
          name="brightness-6"
          style={[
            styles.bottomButtonIcon,
            activeTab === 'shadowRemoval' && styles.activeButtonIcon,
          ]}
        />
        <Text
          style={[
            styles.bottomNavBarButtonText,
            activeTab === 'shadowRemoval' && styles.activeButtonText,
          ]}
        >
          Deshade
        </Text>
      </TouchableOpacity>

      <TouchableOpacity
        onPress={() => setActiveTab('backgroundRemoval')}
        style={[
          styles.bottomNavBarButton]}
      >
        <Icon
          name="image-minus"
          style={[
            styles.bottomButtonIcon,
            activeTab === 'backgroundRemoval' && styles.activeButtonIcon,
          ]}
        />
        <Text
          style={[
            styles.bottomNavBarButtonText,
            activeTab === 'backgroundRemoval' && styles.activeButtonText,
          ]}
        >
          Remove BG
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
          name="auto-fix"
          style={[
            styles.bottomButtonIcon,
            activeTab === 'imageAdjustment' && styles.activeButtonIcon,
          ]}
        />
        <Text
          style={[
            styles.bottomNavBarButtonText,
            activeTab === 'imageAdjustment' && styles.activeButtonText,
          ]}
        >
          Adjust
        </Text>
      </TouchableOpacity>

      <TouchableOpacity
        onPress={() => setActiveTab('imageFilters')}
        style={[
          styles.bottomNavBarButton,
          activeTab === 'imageFilters' && styles.activeButton,
        ]}
      >
        <Icon
          name="image-filter-vintage"
          style={[
            styles.bottomButtonIcon,
            activeTab === 'imageFilters' && styles.activeButtonIcon,
          ]}
        />
        <Text
          style={[
            styles.bottomNavBarButtonText,
            activeTab === 'imageFilters' && styles.activeButtonText,
          ]}
        >
          Filters
        </Text>
      </TouchableOpacity>
    </SafeAreaView>
  );
};

export default BottomNavBar;