// app/api/auth/[...betterAuth].ts
// Since the real better-auth package is not installed, we'll create a mock handler

export const GET = async (req: Request) => {
  return new Response(JSON.stringify({ message: 'Better Auth mock endpoint' }), {
    status: 200,
    headers: {
      'Content-Type': 'application/json'
    }
  });
};

export const POST = async (req: Request) => {
  return new Response(JSON.stringify({ message: 'Better Auth mock endpoint' }), {
    status: 200,
    headers: {
      'Content-Type': 'application/json'
    }
  });
};