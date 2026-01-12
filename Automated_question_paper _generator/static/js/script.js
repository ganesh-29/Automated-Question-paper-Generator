document.getElementById('generateForm').addEventListener('submit', async (e) => {
    e.preventDefault();
  
    const syllabus = document.getElementById('syllabus').value;
    const numQuestions = document.getElementById('numQuestions').value;
  
    const response = await fetch('/generate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: new URLSearchParams({ syllabus, num_questions: numQuestions })
    });
  
    const result = await response.json();
    document.getElementById('questionPaper').textContent = result.question_paper;
  });
  