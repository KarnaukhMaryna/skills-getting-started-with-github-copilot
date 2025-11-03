from fastapi.testclient import TestClient
from src.app import app

client = TestClient(app)

def test_root_endpoint():
    """Test that root endpoint returns successfully"""
    response = client.get("/")
    assert response.status_code == 200  # Success
    assert response.url.path == "/static/index.html"  # Verify we ended up at the right page

def test_get_activities():
    """Test retrieving all activities"""
    response = client.get("/activities")
    assert response.status_code == 200
    activities = response.json()
    
    # Check if activities is a dict and contains expected fields
    assert isinstance(activities, dict)
    for activity_name, details in activities.items():
        assert isinstance(activity_name, str)
        assert "description" in details
        assert "schedule" in details
        assert "max_participants" in details
        assert "participants" in details
        assert isinstance(details["participants"], list)

def test_signup_for_activity():
    """Test signing up for an activity"""
    # Test successful signup
    response = client.post("/activities/Chess Club/signup?email=test@mergington.edu")
    assert response.status_code == 200
    assert "message" in response.json()
    
    # Test signing up for non-existent activity
    response = client.post("/activities/NonExistentClub/signup?email=test@mergington.edu")
    assert response.status_code == 404
    
    # Test duplicate signup
    response = client.post("/activities/Chess Club/signup?email=test@mergington.edu")
    assert response.status_code == 400
    assert "already signed up" in response.json()["detail"].lower()

def test_unregister_from_activity():
    """Test unregistering from an activity"""
    # First sign up a test user
    email = "unregister_test@mergington.edu"
    activity = "Chess Club"
    client.post(f"/activities/{activity}/signup?email={email}")
    
    # Test successful unregistration
    response = client.delete(f"/activities/{activity}/unregister?email={email}")
    assert response.status_code == 200
    assert "message" in response.json()
    
    # Test unregistering from non-existent activity
    response = client.delete(f"/activities/NonExistentClub/unregister?email={email}")
    assert response.status_code == 404
    
    # Test unregistering when not signed up
    response = client.delete(f"/activities/{activity}/unregister?email={email}")
    assert response.status_code == 400
    assert "not signed up" in response.json()["detail"].lower()

def test_activity_capacity():
    """Test activity capacity limits"""
    activity = "Chess Club"
    response = client.get("/activities")
    max_participants = response.json()[activity]["max_participants"]
    
    # Clear existing participants
    current_participants = response.json()[activity]["participants"]
    for participant in current_participants:
        client.delete(f"/activities/{activity}/unregister?email={participant}")
    
    # Try to fill up the activity
    for i in range(max_participants):
        email = f"student{i}@mergington.edu"
        response = client.post(f"/activities/{activity}/signup?email={email}")
        assert response.status_code == 200
    
    # Verify that activity is full
    response = client.get("/activities")
    assert len(response.json()[activity]["participants"]) == max_participants