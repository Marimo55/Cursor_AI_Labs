"""
Data processing module for batch operations
"""
import os
import logging
from datetime import datetime
import pandas as pd
import numpy as np
from prometheus_client import Counter, Histogram, start_http_server

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

processed_records = Counter('processed_records_total', 'Total records processed')
processing_duration = Histogram('processing_duration_seconds', 'Time spent processing data')

class DataProcessor:
    """Main data processor class"""
    
    def __init__(self, config=None):
        self.config = config or {}
        self.batch_size = self.config.get('batch_size', 1000)
        logger.info(f"DataProcessor initialized with batch_size={self.batch_size}")
    
    @processing_duration.time()
    def process_batch(self, data):
        """Process a batch of data"""
        logger.info(f"Processing batch of {len(data)} records")
        
        try:
            df = pd.DataFrame(data)
            
            df['processed_at'] = datetime.now().isoformat()
            df['status'] = 'processed'
            
            if 'value' in df.columns:
                df['normalized_value'] = (df['value'] - df['value'].mean()) / df['value'].std()
            
            processed_records.inc(len(df))
            
            logger.info(f"Successfully processed {len(df)} records")
            return df.to_dict('records')
            
        except Exception as e:
            logger.error(f"Error processing batch: {str(e)}")
            raise
    
    def validate_data(self, data):
        """Validate input data"""
        if not data:
            raise ValueError("Empty data provided")
        
        if not isinstance(data, list):
            raise TypeError("Data must be a list")
        
        return True
    
    def aggregate_results(self, results):
        """Aggregate processing results"""
        df = pd.DataFrame(results)
        
        summary = {
            'total_records': len(df),
            'processed_at': datetime.now().isoformat(),
            'statistics': {}
        }
        
        if 'value' in df.columns:
            summary['statistics'] = {
                'mean': float(df['value'].mean()),
                'median': float(df['value'].median()),
                'std': float(df['value'].std()),
                'min': float(df['value'].min()),
                'max': float(df['value'].max())
            }
        
        return summary

def main():
    """Main entry point"""
    logger.info("Starting data processor")
    
    start_http_server(8000)
    
    processor = DataProcessor()
    
    sample_data = [
        {'id': i, 'value': np.random.randn()}
        for i in range(100)
    ]
    
    results = processor.process_batch(sample_data)
    summary = processor.aggregate_results(results)
    
    logger.info(f"Processing complete: {summary}")

if __name__ == '__main__':
    main()
