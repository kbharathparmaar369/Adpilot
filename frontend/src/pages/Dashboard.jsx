import { useAuth } from "../context/AuthContext";

export default function Dashboard() {
  const { user, logout } = useAuth();

  return (
    <div className="min-h-screen bg-slate-100 p-8">
      <div className="mx-auto max-w-3xl rounded-xl border border-slate-200 bg-white p-8 shadow-sm">
        <h1 className="text-2xl font-semibold text-slate-900">
          Welcome, {user.name}
        </h1>
        <p className="mt-1 text-slate-500">Workspace: {user.workspace_name}</p>
        <p className="mt-1 text-sm text-slate-400">{user.email}</p>
        <button
          onClick={logout}
          className="mt-6 rounded-lg border border-slate-300 px-4 py-2 text-sm hover:bg-slate-50"
        >
          Log out
        </button>
      </div>
    </div>
  );
}
