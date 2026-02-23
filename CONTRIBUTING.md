# Contributing to SupplyMind AI 🤝

Thank you for your interest in contributing to SupplyMind AI! This guide will help you get started with contributing to our AI-powered supply chain management platform.

## 🚀 Quick Start for Contributors

### **1. Prerequisites**
- Python 3.8+
- Node.js 18+
- Git
- MongoDB (optional for development)

### **2. Setup Development Environment**

#### **Fork and Clone**
```bash
# Fork the repository on GitHub first
git clone https://github.com/YOUR_USERNAME/supplymind-ai.git
cd supplymind-ai
```

#### **Backend Setup**
```bash
cd backend
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # Configure your environment
python manage.py migrate
python manage.py runserver 8000
```

#### **Frontend Setup**
```bash
cd frontend
npm install
npm run dev
```

### **3. Create Feature Branch**
```bash
git checkout -b feature/your-feature-name
# or
git checkout -b bugfix/bug-description
# or
git checkout -b docs/documentation-update
```

## 📋 How to Contribute

### **Bug Reports**
1. Check existing issues first
2. Use the bug report template
3. Include steps to reproduce
4. Add screenshots if applicable

### **Feature Requests**
1. Check if feature already exists
2. Use the feature request template
3. Describe the use case clearly
4. Consider implementation complexity

### **Code Contributions**

#### **Backend Contributions**
- **AI/ML Models**: Add new models in `backend/ai_services/`
- **API Endpoints**: Add new views in `backend/api/views.py`
- **Database Models**: Add models in relevant apps
- **Tests**: Add tests in `backend/tests/`

#### **Frontend Contributions**
- **Components**: Add reusable components in `frontend/src/components/`
- **Pages**: Add new pages in `frontend/src/pages/`
- **Hooks**: Add custom hooks in `frontend/src/hooks/`
- **Styles**: Add styles in `frontend/src/styles/`

#### **Documentation**
- **API Docs**: Update in `backend/api/docs/`
- **README**: Update main documentation
- **Code Comments**: Add inline documentation

## 🎯 Areas Where We Need Help

### **High Priority**
1. **MongoDB Integration** - Complete database migration
2. **Authentication System** - User registration, login, roles
3. **Real-time Updates** - WebSocket implementation
4. **Testing** - Unit tests, integration tests
5. **Error Handling** - Comprehensive error management

### **Medium Priority**
1. **UI/UX Improvements** - Better responsive design
2. **Performance Optimization** - Caching, database optimization
3. **API Documentation** - Detailed API docs with examples
4. **Mobile Responsiveness** - Better mobile experience
5. **Accessibility** - ARIA labels, keyboard navigation

### **Low Priority**
1. **Internationalization** - Multi-language support
2. **Dark Mode** - Theme switching
3. **Advanced Analytics** - More sophisticated charts
4. **Export Features** - PDF, Excel exports
5. **Integrations** - Third-party service integrations

## 📝 Development Guidelines

### **Code Style**
- **Python**: Follow PEP 8, use Black formatter
- **TypeScript**: Use ESLint and Prettier
- **File Naming**: kebab-case for files, PascalCase for components
- **Variable Naming**: camelCase for variables, snake_case for Python

### **Git Workflow**
```bash
# 1. Create feature branch
git checkout -b feature/your-feature

# 2. Make changes and commit
git add .
git commit -m "feat: Add your feature description"

# 3. Push to your fork
git push origin feature/your-feature

# 4. Create pull request
```

### **Commit Message Format**
```
type(scope): description

feat(ai): Add demand forecasting model
fix(api): Resolve authentication issue
docs(readme): Update installation guide
test(models): Add unit tests for risk scoring
refactor(db): Optimize database queries
```

### **Types of Commits**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

## 🧪 Testing Guidelines

### **Backend Testing**
```bash
cd backend
python manage.py test
python manage.py test app_name.tests.TestClassName
python manage.py test --coverage
```

### **Frontend Testing**
```bash
cd frontend
npm test
npm run test:coverage
npm run test:e2e
```

### **Test Coverage**
- Aim for >80% code coverage
- Test all API endpoints
- Test all AI/ML models
- Test all user interactions

## 📊 Code Review Process

### **Before Submitting PR**
1. **Test your changes** thoroughly
2. **Update documentation** if needed
3. **Follow code style** guidelines
4. **Add tests** for new features
5. **Check for breaking changes**

### **PR Template**
```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] All tests pass
- [ ] Added new tests
- [ ] Manual testing completed

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] No breaking changes
```

### **Review Guidelines**
- Be constructive and respectful
- Focus on code quality, not style preferences
- Ask questions if something is unclear
- Suggest improvements, don't just point out issues

## 🏷️ Issue Templates

### **Bug Report Template**
```markdown
**Bug Description**
Clear description of the bug

**Steps to Reproduce**
1. Go to...
2. Click on...
3. See error

**Expected Behavior**
What should happen

**Actual Behavior**
What actually happens

**Screenshots**
Add screenshots if applicable

**Environment**
- OS: [e.g. Windows 10, macOS 12.0]
- Browser: [e.g. Chrome, Firefox]
- Version: [e.g. v1.0.0]
```

### **Feature Request Template**
```markdown
**Feature Description**
Clear description of the feature

**Problem Statement**
What problem does this solve?

**Proposed Solution**
How should this be implemented?

**Alternatives Considered**
What other approaches did you consider?

**Additional Context**
Any other relevant information
```

## 🎖️ Recognition

### **Contributor Recognition**
- Contributors listed in README
- Top contributors in GitHub stats
- Special thanks in release notes
- Contributor badges on issues

### **Types of Contributions**
- **Code**: Features, bug fixes, tests
- **Documentation**: README, API docs, tutorials
- **Design**: UI/UX improvements, logos
- **Community**: Support, discussions, feedback
- **Infrastructure**: CI/CD, deployment, monitoring

## 📞 Getting Help

### **Communication Channels**
- **GitHub Issues**: For bugs and feature requests
- **GitHub Discussions**: For general questions
- **Discord/Slack**: For real-time chat (if available)
- **Email**: wahab.hammoud@e-polytechnique.ma

### **Resources**
- [Django Documentation](https://docs.djangoproject.com/)
- [Next.js Documentation](https://nextjs.org/docs)
- [Scikit-learn Documentation](https://scikit-learn.org/)
- [MongoDB Documentation](https://docs.mongodb.com/)

## 🎯 Good First Issues

Look for issues labeled `good first issue` for beginner-friendly contributions:
- Documentation improvements
- Small bug fixes
- Test additions
- UI improvements
- Code refactoring

## 🚀 Release Process

### **Version Bumping**
- `patch`: 1.0.0 → 1.0.1 (bug fixes)
- `minor`: 1.0.0 → 1.1.0 (new features)
- `major`: 1.0.0 → 2.0.0 (breaking changes)

### **Release Checklist**
- [ ] All tests pass
- [ ] Documentation updated
- [ ] Changelog updated
- [ ] Version bumped
- [ ] Tag created
- [ ] Release published

## 🙏 Thank You!

Thank you for contributing to SupplyMind AI! Your contributions help make this project better for everyone.

**Remember:**
- Be patient with yourself and others
- Ask questions if you're unsure
- Start small and build up
- Every contribution matters

Happy coding! 🚀

---

**Maintainer**: Wahab Hammoud  
**Email**: wahab.hammoud@e-polytechnique.ma  
**GitHub**: @WahabHammoud
