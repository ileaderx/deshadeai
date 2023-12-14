import { StyleSheet } from "react-native";

const styles = StyleSheet.create({
  //shadpow removal app Screen Styles
  shadowAppContainer: {
    flex: 1,
    width: "100%",
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: "#ADD8ED"
  },
  button1: {
    backgroundColor: '#FB9062',
    padding: 12,
    borderRadius: 5,
    margin: 10,

  },
  button2: {
    backgroundColor: '#FB9062',
    padding: 12,
    borderRadius: 5,
    margin: 10,

  },
  button3: {
    backgroundColor: '#EE5D6C',
    padding: 12,
    borderRadius: 5,
    margin: 10,
  },
  button4: {
    backgroundColor: '#EE5D6C',
    padding: 12,
    borderRadius: 5,
    margin: 10,
  },
  button5: {
    backgroundColor: '#FB9062',
    padding: 12,
    borderRadius: 5,
    margin: 10,
  },
  buttonText: {
    color: 'white',
    fontSize: 18,
    fontWeight: 'bold',
  },
  buttonContainer: {
    flexDirection: 'row', 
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
    textShadowColor: '#EE5D6C', // Color of the text stroke
    textShadowOffset: { width: 1, height: 1 }, // Offset of the stroke
    textShadowRadius: 2,
  },

  //Loading Screen Styles
  loadingScreenContainer: {
    flex: 1,
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: "#ADD8ED"
  },
  logo: {
    width: 100, // Adjust the width and height as needed
    height: 100,
    marginBottom: 20, // Add some margin to separate the logo from the loading bar
  },
  h1: {
    color: 'white',
    fontSize: 32,
    fontWeight: 'bold',
    margin: 20,
    textAlign: 'center',
    textShadowColor: '#FB9062', // Color of the text stroke
    textShadowOffset: { width: 1, height: 1 }, // Offset of the stroke
    textShadowRadius: 2,
  },
  h3: {
    color: 'white',
    fontSize: 18,
    fontWeight: 'bold',
    marginTop: 10,
    marginBottom: 20,
    textAlign: 'center',
    textShadowColor: '#FB9062', // Color of the text stroke
    textShadowOffset: { width: 1, height: 1 }, // Offset of the stroke
    textShadowRadius: 2,
  },
  loadingScreenHeading: {
    color: 'white',
    fontSize: 20,
    fontWeight: 'bold',
    marginTop: 10,
    marginBottom: 25,
    textAlign: 'center',
    textShadowColor: '#FB9062', // Color of the text stroke
    textShadowOffset: { width: 1, height: 1 }, // Offset of the stroke
    textShadowRadius: 2,
  },
  //App.js style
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
  buttonIcon:{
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
    marginTop: 5, // Add a margin for separation between icon and text
  },
});

export default styles