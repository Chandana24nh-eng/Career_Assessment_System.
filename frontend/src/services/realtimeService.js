// services/realtimeService.js
import apiService from './api';

class RealtimeService {
  constructor() {
    this.listeners = [];
    this.pollingInterval = null;
    this.assessmentId = '';
    try {
      this.assessmentId = localStorage.getItem('assessmentId') || '';
    } catch (e) {
      console.warn('Unable to access localStorage for assessmentId');
      this.assessmentId = '';
    }
  }

  // Add a listener for real-time updates
  addListener(callback) {
    this.listeners.push(callback);
  }

  // Remove a listener
  removeListener(callback) {
    this.listeners = this.listeners.filter(listener => listener !== callback);
  }

  // Notify all listeners with new data
  notifyListeners(data) {
    // Add a small delay to allow UI to prepare for animation
    setTimeout(() => {
      this.listeners.forEach(callback => {
        try {
          callback(data);
        } catch (error) {
          console.error('Error in realtime listener:', error);
        }
      });
    }, 50);
  }

  // Fetch latest results
  async fetchResults() {
    try {
      if (!this.assessmentId) {
        // If no assessment ID, notify with null data
        this.notifyListeners(null);
        return null;
      }

      const results = await apiService.getResults(this.assessmentId);
      this.notifyListeners(results);
      return results;
    } catch (error) {
      console.error('Failed to fetch real-time results:', error);
      // Even if there's an error, we still want to notify listeners
      // This allows the UI to show appropriate error messages
      this.notifyListeners(null);
      throw error;
    }
  }

  // Start polling for real-time updates
  startPolling(interval = 5000) {
    // Clear any existing interval
    if (this.pollingInterval) {
      clearInterval(this.pollingInterval);
    }

    // Start new polling interval
    this.pollingInterval = setInterval(async () => {
      try {
        console.log('Fetching real-time updates...');
        await this.fetchResults();
      } catch (error) {
        console.error('Error during polling:', error);
      }
    }, interval);
  }

  // Stop polling
  stopPolling() {
    if (this.pollingInterval) {
      clearInterval(this.pollingInterval);
      this.pollingInterval = null;
    }
  }

  // Set assessment ID
  setAssessmentId(assessmentId) {
    this.assessmentId = assessmentId || '';
  }
}

// Export singleton instance
export default new RealtimeService();