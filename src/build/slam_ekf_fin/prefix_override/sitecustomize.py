import sys
if sys.prefix == '/usr':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/workspaces/vscode_ros2_workspace/src/install/slam_ekf_fin'
