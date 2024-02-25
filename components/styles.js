//styles.js
import { StyleSheet, StatusBar } from "react-native";

const styles = StyleSheet.create({
  shadowAppContainer: {
    flex: 1,
    paddingTop: StatusBar.currentHeight,
    width: "100%",
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: "#ADD8ED",
    marginVertical: -50,
  },
  scrollView: {
    backgroundColor: '#ADD8ED',
    marginHorizontal: 20,
    marginVertical: 100,
  },
  pickImageButton: {
    backgroundColor: '#FB9062',
    padding: 12,
    borderRadius: 5,
    margin: 10,
    alignSelf: 'center',
    display: 'flex',
    flexDirection: 'row',
  },
  deleteImageButton: {
    backgroundColor: '#FB9062',
    padding: 12,
    borderRadius: 5,
    margin: 10,
    alignSelf: 'center',
    display: 'flex',
    flexDirection: 'row',
  },
  applyAdjustmentsButton: {
    backgroundColor: '#EE5D6C',
    padding: 12,
    borderRadius: 5,
    margin: 10,
    width: 180,
    alignSelf: 'center',
    display: 'flex',
    flexDirection: 'row'
  },
  bgRemovalButton: {
    backgroundColor: '#EE5D6C',
    padding: 12,
    borderRadius: 5,
    margin: 10,
    width: 125,
    alignSelf: 'center',
    display: 'flex',
    flexDirection: 'row'
  },
  deshadeButton: {
    backgroundColor: '#EE5D6C',
    padding: 12,
    borderRadius: 5,
    margin: 10,
    alignSelf: 'center',
    display: 'flex',
    flexDirection: 'row'
  },
  saveButton: {
    backgroundColor: '#FB9062',
    padding: 12,
    borderRadius: 5,
    margin: 10,
    width: 150,
    alignSelf: 'center',
    display: 'flex',
    flexDirection: 'row'
  },
  buttonText: {
    color: 'white',
    fontSize: 18,
    fontWeight: 'bold',
  },
  buttonContainer: {
    flexDirection: 'row',
    justifyContent: 'center',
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
    alignSelf: 'center'
  },
  loadingContainer: {
    position: 'absolute',
    width: "100%",
    height: "100%",
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: 'rgba(0, 0, 0, 0.5)',
  },
  shadowAppHeading: {
    color: 'white',
    fontSize: 20,
    fontWeight: 'bold',
    marginBottom: 20,
    textAlign: 'center',
    textShadowColor: '#EE5D6C', 
    textShadowOffset: { width: 1, height: 1 }, 
    textShadowRadius: 2,
  },

  loadingScreenContainer: {
    flex: 1,
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: "#ADD8ED",
    marginVertical: -50
  },
  logo: {
    width: 100,
    height: 100,
    marginBottom: 20, 
  },
  h1: {
    color: 'white',
    fontSize: 32,
    fontWeight: 'bold',
    margin: 20,
    textAlign: 'center',
    textShadowColor: '#FB9062', 
    textShadowOffset: { width: 1, height: 1 }, 
    textShadowRadius: 2,
  },
  h3: {
    color: 'white',
    fontSize: 18,
    fontWeight: 'bold',
    marginTop: 10,
    marginBottom: 20,
    textAlign: 'center',
    textShadowColor: '#FB9062',
    textShadowOffset: { width: 1, height: 1 },
    textShadowRadius: 2,
  },
  loadingScreenHeading: {
    color: 'white',
    fontSize: 20,
    fontWeight: 'bold',
    marginTop: 10,
    marginBottom: 25,
    textAlign: 'center',
    textShadowColor: '#FB9062',
    textShadowOffset: { width: 1, height: 1 }, 
    textShadowRadius: 2,
  },
  appContainer: {
    flex: 1,
    backgroundColor: '#ADD8ED',
    alignItems: 'center',
    justifyContent: 'center',
  },
  bottomNavBarContainer: {
    flexDirection: 'row',
    justifyContent: 'space-around',
    alignItems: 'center',
    paddingVertical: 10,
    position: 'absolute',
    bottom: 0,
    left: 0,
    right: 0,
    backgroundColor: 'rgba(255, 255, 255, 0.15)',
    backdropFilter: 'blur(10px)', 
  },
  bottomNavBarButton: {
    alignItems: 'center',
    marginBottom: 15,
  },
  bottomButtonIcon:{
    fontSize: 25, 
    color: 'white',
  },
  activeButtonIcon:{
    color: '#EE5D6C'
  },
  activeButtonText:{
    color: '#EE5D6C'
  },
  bottomNavBarButtonText: {
    color: 'white',
    fontSize: 12,
    fontWeight: 'bold',
    marginTop: 5,
  },
  filterButton: {
    marginRight: 10,
    padding: 10,
    backgroundColor: '#EE5D6C',
    borderRadius: 5,
  },
  filterButtonText: {
    color: '#fff',
    fontWeight: 'bold',
    fontSize: 16,
    textAlign: 'center'
  },
  filterPreviewImage: {
    width: 50,
    height: 50,
    resizeMode: 'cover',
    marginTop: 5,
  },
  loadingContainer: {
    ...StyleSheet.absoluteFillObject,
    backgroundColor: 'rgba(0, 0, 0, 0.5)',
    justifyContent: 'center',
    alignItems: 'center',
  },
  sliderContainer:{
    flexDirection: 'row',
    display: 'flex',
    marginBottom: 10,
    left: 10,
  },
  sliderBar: {
    display: 'flex',
    flexDirection: 'row',
    width: 200,
    marginLeft: 10,    
  },
  sliderText: {
    fontWeight: 'bold'
  },
  sliderIcon: {
    color: '#FFF',
    justifyContent: 'center',
    fontSize: 20,
    marginRight: 5,
    top: -4,
    textAlignVertical: 'center',
  },
  buttonIcon:{
    fontSize: 18, 
    color: 'white',
    right: 2,
  },
});

export default styles