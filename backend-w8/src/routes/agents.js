const { body } = require('express-validator');
const agentController = require('../controllers/agentController');

const router = require('express').Router();

// Validation middleware
const createAgentValidation = [
  body('agentId').notEmpty().withMessage('agentId is required'),
  body('name').notEmpty().withMessage('name is required'),
  body('role').notEmpty().withMessage('role is required')
];

// Routes
router.get('/', agentController.getAllAgents);
router.get('/stats', agentController.getAgentStats);
router.get('/:agentId', agentController.getAgentById);
router.post('/', createAgentValidation, agentController.createAgent);
router.patch('/:agentId', agentController.updateAgent);
router.delete('/:agentId', agentController.deleteAgent);
router.post('/:agentId/xp', agentController.addXP);

module.exports = router;
