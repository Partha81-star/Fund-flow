# 🧪 Testing Guide

## Pre-Demo Testing Checklist

### Installation Verification

1. **Run verification script:**
```bash
python verify_installation.py
```

Expected output: All checks should pass ✅

2. **Manual dependency check:**
```bash
pip list | grep -E "streamlit|pandas|numpy|plotly|networkx|scikit-learn|faker"
```

All packages should be listed with version numbers.

### Application Startup Test

1. **Start the application:**
```bash
streamlit run app.py
```

2. **Verify startup:**
- Application should open in browser automatically
- URL should be `http://localhost:8501`
- No error messages in terminal
- Sidebar should be visible
- Title should display correctly

### Feature Testing

## Test 1: Data Loading

**Steps:**
1. Click "🚀 Load Data" button in sidebar
2. Wait for completion (10-15 seconds)

**Expected Results:**
- ✅ Loading spinner appears
- ✅ Success message: "Data loaded successfully!"
- ✅ Status changes to "✅ System Active"
- ✅ Dashboard shows metrics
- ✅ No error messages

**If Failed:**
- Check console for errors
- Verify utils/ folder exists
- Ensure all .py files in utils/ are present

## Test 2: Dashboard Display

**Steps:**
1. Ensure data is loaded
2. View dashboard page

**Expected Results:**
- ✅ Four metric cards display numbers
- ✅ Risk distribution pie chart renders
- ✅ Transaction volume trend line chart renders
- ✅ High priority alerts section shows (may be empty or populated)
- ✅ All numbers are realistic (not NaN or infinity)

**Key Metrics to Verify:**
- Total Transactions: Should be 5000+
- Total Volume: Should be in millions
- High Risk Alerts: Should be 10-30
- Active Accounts: Should be 100

## Test 3: Network Analysis

**Steps:**
1. Navigate to "🕸️ Network Analysis"
2. Keep default settings
3. Click "Generate Network Graph"

**Expected Results:**
- ✅ Loading spinner appears
- ✅ Network graph renders within 5 seconds
- ✅ Nodes (circles) are visible
- ✅ Edges (lines) connect nodes
- ✅ Colors are visible (red, orange, green)
- ✅ Hovering over nodes shows information
- ✅ Graph is interactive (can zoom/pan)

**Test Interactions:**
- Hover over a node → Should show account details
- Hover over an edge → Should show transaction info
- Zoom in/out → Graph should scale
- Pan → Graph should move

**If Failed:**
- Check browser console for JavaScript errors
- Try reducing "Maximum Nodes" to 20
- Increase "Minimum Transaction Amount" to 10000

## Test 4: Fraud Detection

**Steps:**
1. Navigate to "🎯 Fraud Detection"
2. Keep default filters (HIGH, MEDIUM)
3. View results

**Expected Results:**
- ✅ Multiple cases displayed (20-40)
- ✅ Each case shows:
  - Account ID
  - Risk Level (HIGH/MEDIUM)
  - Fraud Score (0.0-1.0)
  - Transaction Count
  - Total Amount
  - Patterns list
- ✅ Cases are sorted by fraud score (highest first)
- ✅ Color coding matches risk level

**Test Filters:**
1. Select only "HIGH" risk → Should show fewer cases
2. Adjust fraud score slider → Should filter results
3. Select specific patterns → Should filter accordingly

## Test 5: Pattern Analysis

**Steps:**
1. Navigate to "📊 Pattern Analysis"
2. Check each tab

**Tab 1: Temporal Patterns**
- ✅ Hourly distribution bar chart renders
- ✅ Day of week bar chart renders
- ✅ Charts show realistic distributions

**Tab 2: Amount Patterns**
- ✅ Amount distribution histogram renders
- ✅ Potential structuring metric displays
- ✅ Scatter plot renders (if cases exist)

**Tab 3: Behavioral Patterns**
- ✅ Pattern expanders are present
- ✅ Clicking expander shows data or "No cases" message
- ✅ At least some patterns have cases

## Test 6: AI Chatbot

**Steps:**
1. Navigate to "💬 AI Assistant"
2. Test quick questions
3. Test custom queries

**Quick Questions to Test:**
1. Click "How many high-risk alerts?"
   - ✅ Response appears
   - ✅ Shows specific number
   - ✅ Includes relevant statistics

2. Click "What are common fraud patterns?"
   - ✅ Lists detected patterns
   - ✅ Shows counts for each
   - ✅ Includes descriptions

3. Click "Show transaction trends"
   - ✅ Shows trend analysis
   - ✅ Includes averages
   - ✅ Indicates trend direction

4. Click "Explain risk scoring"
   - ✅ Explains methodology
   - ✅ Lists all patterns
   - ✅ Shows risk levels

**Custom Queries to Test:**
- "How many accounts?"
- "What should I investigate?"
- "Tell me about alerts"

**Expected Results:**
- ✅ All responses are relevant
- ✅ No error messages
- ✅ Chat history persists
- ✅ Responses are well-formatted

## Test 7: Case Reports

**Steps:**
1. Navigate to "📝 Case Reports"
2. Select an account from dropdown
3. Click "Generate FIU Report"

**Expected Results:**
- ✅ Success message appears
- ✅ Report displays with all sections:
  - Report ID
  - Generated timestamp
  - Priority level
  - Case Summary
  - Account Details
  - Detected Patterns
  - Recommendations
- ✅ Download button appears
- ✅ Clicking download saves JSON file
- ✅ JSON file is valid and readable

**Verify Report Contents:**
- Report ID format: FIU-YYYYMMDD-ACCXXXXXX
- All fields have values (not null/empty)
- Amounts are formatted correctly
- Dates are in ISO format

## Test 8: Data Refresh

**Steps:**
1. Click "🔄 Refresh Data" in sidebar
2. Wait for completion

**Expected Results:**
- ✅ Loading spinner appears
- ✅ Data reloads successfully
- ✅ Metrics update with new values
- ✅ Previous selections are cleared
- ✅ No errors occur

## Performance Testing

### Load Time Test
**Acceptable Times:**
- Initial app load: < 5 seconds
- Data generation: < 15 seconds
- Network graph generation: < 10 seconds
- Page navigation: < 1 second
- Chatbot response: < 2 seconds
- Report generation: < 3 seconds

### Memory Test
**Steps:**
1. Open Task Manager / Activity Monitor
2. Note memory usage
3. Load data and use all features
4. Check memory usage

**Expected:**
- Initial: ~200-300 MB
- After data load: ~400-600 MB
- Should not exceed 1 GB
- No memory leaks (usage should stabilize)

## Browser Compatibility

Test in multiple browsers:
- ✅ Chrome (recommended)
- ✅ Firefox
- ✅ Edge
- ✅ Safari (if on Mac)

**Each browser should:**
- Display all elements correctly
- Render charts properly
- Handle interactions smoothly
- Show no console errors

## Error Handling Tests

### Test Invalid Scenarios

1. **Empty Data Test:**
   - Start app without loading data
   - ✅ Should show warning message
   - ✅ Should not crash

2. **Filter Edge Cases:**
   - Set minimum amount very high (e.g., 1000000)
   - ✅ Should show "No data" message
   - ✅ Should not crash

3. **Network Overload:**
   - Set max nodes to 100
   - Set min amount to 0
   - ✅ Should handle gracefully
   - ✅ May be slow but shouldn't crash

## Demo Day Checklist

### 1 Day Before
- [ ] Run full test suite
- [ ] Test on presentation laptop
- [ ] Test with projector/external display
- [ ] Verify internet connection
- [ ] Prepare backup (screenshots/video)
- [ ] Print documentation

### 2 Hours Before
- [ ] Close all unnecessary applications
- [ ] Clear browser cache
- [ ] Restart computer
- [ ] Test application startup
- [ ] Load fresh data
- [ ] Verify all features work

### 30 Minutes Before
- [ ] Start application
- [ ] Load data
- [ ] Test one feature from each module
- [ ] Keep application running
- [ ] Have backup browser tab ready

### During Demo
- [ ] Don't close the application
- [ ] Have backup screenshots ready
- [ ] Know how to recover from errors
- [ ] Stay calm if issues occur

## Troubleshooting Guide

### Issue: Application won't start
**Solutions:**
1. Check Python version: `python --version`
2. Reinstall dependencies: `pip install -r requirements.txt --force-reinstall`
3. Check port 8501 is free: `netstat -an | grep 8501`
4. Try different port: `streamlit run app.py --server.port 8502`

### Issue: Data won't load
**Solutions:**
1. Check console for error messages
2. Verify utils/ folder exists
3. Check file permissions
4. Try refreshing the page
5. Restart the application

### Issue: Charts not rendering
**Solutions:**
1. Clear browser cache
2. Try different browser
3. Check browser console for errors
4. Verify plotly is installed: `pip show plotly`
5. Update plotly: `pip install --upgrade plotly`

### Issue: Slow performance
**Solutions:**
1. Reduce number of nodes in network graph
2. Increase minimum transaction amount filter
3. Close other applications
4. Restart the application
5. Check system resources

### Issue: Chatbot not responding
**Solutions:**
1. Check if data is loaded
2. Try a different question
3. Refresh the page
4. Check console for errors

## Success Criteria

Before demo, verify:
- ✅ All 7 tests pass
- ✅ Performance is acceptable
- ✅ No console errors
- ✅ All features work smoothly
- ✅ Data looks realistic
- ✅ Charts render correctly
- ✅ Chatbot responds appropriately
- ✅ Reports generate successfully

## Final Verification

Run this quick test sequence:
1. Start app (< 5 sec)
2. Load data (< 15 sec)
3. View dashboard (instant)
4. Generate network graph (< 10 sec)
5. Check fraud detection (instant)
6. Ask chatbot question (< 2 sec)
7. Generate report (< 3 sec)

**Total time: < 45 seconds**

If all steps complete successfully, you're ready for the demo! 🎉

---

**Good luck with your presentation! 🏆**
