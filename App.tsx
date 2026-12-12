import { StatusBar } from 'expo-status-bar';
import { StyleSheet, Text, View } from 'react-native';

export default function App() {
  return (
    <View style={styles.container}>
      <Text style={styles.title}>React Native runtime is running</Text>
      <Text style={styles.sub}>Expo Code host · Expo SDK 58 / RN 0.88</Text>
      <Text style={styles.hint}>This is the readiness check for the native preview host.</Text>
      <StatusBar style="light" />
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#4F46E5',
    alignItems: 'center',
    justifyContent: 'center',
    paddingHorizontal: 28,
  },
  title: {
    color: '#FFFFFF',
    fontSize: 24,
    fontWeight: '700',
    textAlign: 'center',
  },
  sub: {
    color: '#C7D2FE',
    fontSize: 15,
    marginTop: 12,
    textAlign: 'center',
  },
  hint: {
    color: '#A5B4FC',
    fontSize: 12,
    marginTop: 28,
    textAlign: 'center',
  },
});
