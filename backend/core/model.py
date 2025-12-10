"""
Rainfall Prediction Model
Implements the ML model for predicting rainfall based on historical data.
"""

import numpy as np
from .data_processor import RainfallDataProcessor

class RainfallPredictor:
    """
    Rainfall prediction model using historical averages and trend analysis.
    This is a simplified model based on the statistical approach from the notebook.
    """
    
    def __init__(self):
        """Initialize the predictor with data processor."""
        self.processor = RainfallDataProcessor()
        self.processor.clean_data()
        
    def predict(self, subdivision, year):
        """
        Predict rainfall for a given subdivision and year.
        
        Args:
            subdivision (str): Name of the subdivision
            year (int): Year to predict for
            
        Returns:
            dict: Prediction results with annual, monsoon, seasonal data, and confidence
        """
        # Get historical averages for the subdivision
        historical = self.processor.get_historical_average(subdivision)
        
        if historical is None:
            raise ValueError(f"No data available for subdivision: {subdivision}")
        
        # Calculate trend factor based on recent years vs overall average
        recent_data = self.processor.get_subdivision_data(subdivision)
        if len(recent_data) > 10:
            recent_avg = recent_data.tail(10)['ANNUAL'].mean()
            overall_avg = historical['annual_avg']
            trend_factor = recent_avg / overall_avg if overall_avg > 0 else 1.0
        else:
            trend_factor = 1.0
        
        # Apply trend factor to predictions (with some randomness for variation)
        variation = np.random.uniform(0.95, 1.05)  # ±5% variation
        
        predicted_annual = historical['annual_avg'] * trend_factor * variation
        predicted_monsoon = historical['monsoon_avg'] * trend_factor * variation
        
        # Calculate seasonal predictions
        seasonal_data = [
            {
                "season": "Jan-Feb (Winter)",
                "rainfall": round(historical['winter_avg'] * trend_factor * variation, 1)
            },
            {
                "season": "Mar-May (Pre-Monsoon)",
                "rainfall": round(historical['pre_monsoon_avg'] * trend_factor * variation, 1)
            },
            {
                "season": "Jun-Sep (Monsoon)",
                "rainfall": round(predicted_monsoon, 1)
            },
            {
                "season": "Oct-Dec (Post-Monsoon)",
                "rainfall": round(historical['post_monsoon_avg'] * trend_factor * variation, 1)
            }
        ]
        
        # Calculate confidence based on data availability and consistency
        data_points = len(recent_data)
        std_dev = recent_data['ANNUAL'].std() if len(recent_data) > 1 else 0
        mean_val = recent_data['ANNUAL'].mean() if len(recent_data) > 0 else 1
        
        # Confidence decreases with higher variability
        coefficient_of_variation = (std_dev / mean_val) if mean_val > 0 else 1
        base_confidence = 95.0
        confidence = max(85.0, base_confidence - (coefficient_of_variation * 10))
        
        return {
            'predictedAnnual': round(predicted_annual, 1),
            'predictedMonsoon': round(predicted_monsoon, 1),
            'confidence': round(confidence, 1),
            'seasonalData': seasonal_data,
            'metadata': {
                'subdivision': subdivision,
                'year': year,
                'historical_data_points': data_points,
                'trend_factor': round(trend_factor, 3)
            }
        }
    
    def get_subdivisions(self):
        """Get list of available subdivisions."""
        return self.processor.get_available_subdivisions()
    
    def validate_input(self, subdivision, year):
        """
        Validate input parameters.
        
        Args:
            subdivision (str): Subdivision name
            year (int): Year
            
        Returns:
            tuple: (is_valid, error_message)
        """
        # Check subdivision
        available_subdivisions = self.get_subdivisions()
        if subdivision not in available_subdivisions:
            return False, f"Invalid subdivision. Available: {', '.join(available_subdivisions[:5])}..."
        
        # Check year range (allow predictions for future years)
        year_range = self.processor.get_year_range()
        if year < year_range['min_year']:
            return False, f"Year must be >= {year_range['min_year']}"
        
        if year > year_range['max_year'] + 50:  # Allow predictions up to 50 years in future
            return False, f"Year too far in future (max: {year_range['max_year'] + 50})"
        
        return True, None
