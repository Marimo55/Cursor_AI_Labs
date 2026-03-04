"""
Unit tests for data processor
"""
import pytest
import pandas as pd
from src.data.processor import DataProcessor

class TestDataProcessor:
    """Test suite for DataProcessor"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.processor = DataProcessor({'batch_size': 100})
    
    def test_initialization(self):
        """Test processor initialization"""
        assert self.processor.batch_size == 100
        assert self.processor.config == {'batch_size': 100}
    
    def test_process_batch_success(self):
        """Test successful batch processing"""
        data = [
            {'id': 1, 'value': 10.5},
            {'id': 2, 'value': 20.3},
            {'id': 3, 'value': 15.7}
        ]
        
        results = self.processor.process_batch(data)
        
        assert len(results) == 3
        assert all('processed_at' in record for record in results)
        assert all('status' in record for record in results)
        assert all(record['status'] == 'processed' for record in results)
    
    def test_process_batch_with_normalization(self):
        """Test batch processing with value normalization"""
        data = [
            {'id': i, 'value': float(i * 10)}
            for i in range(1, 11)
        ]
        
        results = self.processor.process_batch(data)
        
        assert len(results) == 10
        assert all('normalized_value' in record for record in results)
    
    def test_validate_data_success(self):
        """Test data validation with valid input"""
        data = [{'id': 1}, {'id': 2}]
        assert self.processor.validate_data(data) is True
    
    def test_validate_data_empty(self):
        """Test data validation with empty input"""
        with pytest.raises(ValueError, match="Empty data provided"):
            self.processor.validate_data([])
    
    def test_validate_data_wrong_type(self):
        """Test data validation with wrong type"""
        with pytest.raises(TypeError, match="Data must be a list"):
            self.processor.validate_data("not a list")
    
    def test_aggregate_results(self):
        """Test result aggregation"""
        results = [
            {'id': 1, 'value': 10.0},
            {'id': 2, 'value': 20.0},
            {'id': 3, 'value': 30.0}
        ]
        
        summary = self.processor.aggregate_results(results)
        
        assert summary['total_records'] == 3
        assert 'processed_at' in summary
        assert 'statistics' in summary
        assert summary['statistics']['mean'] == 20.0
        assert summary['statistics']['min'] == 10.0
        assert summary['statistics']['max'] == 30.0
    
    def test_process_batch_error_handling(self):
        """Test error handling in batch processing"""
        invalid_data = "not a valid data structure"
        
        with pytest.raises(Exception):
            self.processor.process_batch(invalid_data)
